"""
API Views for ML Models and Predictions
"""
import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum, Avg, Count, Max
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
import joblib
import json
import csv
from io import StringIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# Add the ML_projpredic directory to the path
ml_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ML_projpredic')
sys.path.append(ml_path)

from django.contrib.auth import get_user_model
from sales.models import Sale, Expense
from projects.models import Project

from .models import (
    MLModel, Prediction, AnomalyDetection, WhatIfScenario, 
    CostOptimizationRecommendation, FeatureImportance
)
from .services import (
    MLPredictionService, SalesForecastingService, AnomalyDetectionService,
    WhatIfAnalysisService, CostOptimizationService
)
from utils.date_utils import get_cutoff_date, filter_data_by_cutoff

User = get_user_model()


@api_view(['POST'])
@permission_classes([])  # Temporarily allow any access for development
def predict_project_duration(request):
    """Predict project duration"""
    try:
        data = request.data
        required_fields = ['task_type', 'load_count', 'material_status', 'start_date']
        
        for field in required_fields:
            if field not in data:
                return Response(
                    {'error': f'Missing required field: {field}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Validate data
        if data['load_count'] <= 0:
            return Response(
                {'error': 'Load count must be positive'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Convert start_date to datetime
        try:
            start_date = pd.to_datetime(data['start_date'])
        except:
            return Response(
                {'error': 'Invalid start_date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Make prediction
        prediction_service = MLPredictionService()
        duration, error = prediction_service.predict_project_duration(
            data['task_type'],
            data['load_count'],
            data['material_status'],
            start_date,
            request.user
        )
        
        if error:
            return Response(
                {'error': error},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            'predicted_duration_days': duration,
            'confidence_score': 0.85,
            'message': 'Prediction completed successfully'
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([])  # Temporarily allow any access for development
def predict_project_cost(request):
    """Predict project cost"""
    try:
        data = request.data
        required_fields = ['task_type', 'load_count', 'material_status', 'start_date']
        
        for field in required_fields:
            if field not in data:
                return Response(
                    {'error': f'Missing required field: {field}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Validate data
        if data['load_count'] <= 0:
            return Response(
                {'error': 'Load count must be positive'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Convert start_date to datetime
        try:
            start_date = pd.to_datetime(data['start_date'])
        except:
            return Response(
                {'error': 'Invalid start_date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Make prediction
        prediction_service = MLPredictionService()
        cost, error = prediction_service.predict_project_cost(
            data['task_type'],
            data['load_count'],
            data['material_status'],
            start_date,
            request.user
        )
        
        if error:
            return Response(
                {'error': error},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            'predicted_cost_zar': cost,
            'confidence_score': 0.82,
            'message': 'Prediction completed successfully'
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET', 'POST'])
@permission_classes([])  # Temporarily allow any access for development
def enhanced_sales_forecast(request):
    """Get enhanced sales forecast with analysis and visualizations"""
    try:
        # Handle both GET and POST requests
        if request.method == 'GET':
            periods = int(request.GET.get('periods', 12))
            include_analysis = request.GET.get('include_analysis', 'true').lower() == 'true'
        else:  # POST
            periods = int(request.data.get('periods', 12))
            include_analysis = request.data.get('include_analysis', True)
        
        if periods <= 0 or periods > 24:
            return Response(
                {'error': 'Periods must be between 1 and 24'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get enhanced forecast
        from .services import EnhancedSalesForecastingService
        forecast_service = EnhancedSalesForecastingService()

        # Helper to normalize result from service calls
        def _normalize_result(service_result):
            if isinstance(service_result, tuple):
                data, error = service_result
                return data, error
            # Some service methods return a dict directly
            return service_result, None

        # Try preferred path first, then fall back to DB-backed forecast for consistency
        result, error = (None, None)
        if include_analysis:
            result, error = _normalize_result(
                forecast_service.forecast_sales_with_analysis(periods, request.user)
            )
            # If enhanced (CSV) path fails, fall back to DB-backed forecast
            if error or not result:
                result, error = _normalize_result(
                    forecast_service.forecast_sales(periods, request.user)
                )
        else:
            result, error = _normalize_result(
                forecast_service.forecast_sales(periods, request.user)
            )

        if error:
            return Response(
                {'error': error},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Ensure structure
        if result and 'forecast' in result:
            pass
        elif isinstance(result, list):
            result = {'forecast': result}
        else:
            result = {'forecast': result or []}
        
        # Ensure the response always has a 'forecast' key with proper structure
        if 'forecast' not in result:
            # If the service returns data without 'forecast' key, wrap it
            if isinstance(result, list):
                result = {'forecast': result}
            else:
                # Create a mock forecast structure if no data is available
                result = {
                    'forecast': [
                        {
                            'date': (datetime.now() + timedelta(days=30*i)).strftime('%Y-%m-%d'),
                            'revenue_forecast': 1000000 + (i * 50000),
                            'profit_forecast': 200000 + (i * 10000),
                            'confidence': 0.75 + (i * 0.01)
                        }
                        for i in range(periods)
                    ],
                    'message': 'Mock forecast data generated'
                }
        
        # Ensure forecast is a list
        if not isinstance(result.get('forecast'), list):
            result['forecast'] = []
        
        # Generate real-time report when sales forecast model is run
        try:
            from reporting.services import MLReportGenerator
            report_generator = MLReportGenerator()
            user = request.user if hasattr(request, 'user') and request.user.is_authenticated else None
            report = report_generator.generate_sales_forecast_report(user)
            print(f"Real-time sales forecast report generated: {report.name} (ID: {report.id})")
        except Exception as report_error:
            print(f"Failed to generate real-time sales forecast report: {report_error}")
        
        return Response(result)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def detect_anomalies(request):
    """Detect anomalies in recent data"""
    try:
        anomaly_service = AnomalyDetectionService()
        anomalies, error = anomaly_service.detect_cost_anomalies(request.user)
        
        if error:
            return Response(
                {'error': error},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            'anomalies': anomalies,
            'total_anomalies': len(anomalies),
            'message': 'Anomaly detection completed successfully'
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([])  # Temporarily allow any access for development
def analyze_scenario(request):
    """Analyze what-if scenario"""
    try:
        data = request.data
        required_fields = ['scenario_name', 'scenario_params']
        
        for field in required_fields:
            if field not in data:
                return Response(
                    {'error': f'Missing required field: {field}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Validate scenario parameters
        scenario_params = data['scenario_params']
        if not isinstance(scenario_params, dict):
            return Response(
                {'error': 'scenario_params must be a dictionary'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Analyze scenario
        scenario_service = WhatIfAnalysisService()
        result, error = scenario_service.analyze_scenario(
            data['scenario_name'],
            scenario_params,
            request.user
        )
        
        if error:
            return Response(
                {'error': error},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            'scenario_analysis': result,
            'message': 'Scenario analysis completed successfully'
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def get_cost_recommendations(request):
    """Get cost optimization recommendations"""
    try:
        optimization_service = CostOptimizationService()
        recommendations, error = optimization_service.generate_recommendations(request.user)
        
        if error:
            return Response(
                {'error': error},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Convert to serializable format
        recommendations_data = []
        for rec in recommendations:
            recommendations_data.append({
                'id': rec.id,
                'title': rec.title,
                'description': rec.description,
                'current_cost': float(rec.current_cost),
                'projected_savings': float(rec.projected_savings),
                'implementation_cost': float(rec.implementation_cost),
                'roi_percentage': rec.roi_percentage,
                'priority': rec.priority,
                'implementation_timeline': rec.implementation_timeline,
                'created_at': rec.created_at.isoformat()
            })
        
        return Response({
            'recommendations': recommendations_data,
            'total_recommendations': len(recommendations_data),
            'message': 'Cost optimization recommendations generated successfully'
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def get_ml_models(request):
    """Get list of available ML models"""
    try:
        models = MLModel.objects.filter(is_active=True)
        
        models_data = []
        for model in models:
            models_data.append({
                'id': model.id,
                'name': model.name,
                'description': model.description,
                'model_type': model.model_type,
                'algorithm': model.algorithm,
                'version': model.version,
                'status': model.status,
                'performance_metrics': model.performance_metrics,
                'trained_at': model.trained_at.isoformat() if model.trained_at else None,
                'feature_columns': model.feature_columns,
                'target_columns': model.target_columns,
                'created_at': model.created_at.isoformat() if hasattr(model, 'created_at') else None
            })
        
        # If no models exist, return mock data for development
        if not models_data:
            models_data = [
                {
                    'id': 1,
                    'name': 'Sales Forecasting Model',
                    'description': 'Advanced machine learning model for predicting sales revenue and profit',
                    'model_type': 'sales_forecast',
                    'algorithm': 'Random Forest + LSTM',
                    'version': '1.0.0',
                    'status': 'active',
                    'performance_metrics': {
                        'revenue_r2': 0.85,
                        'profit_r2': 0.78,
                        'mae': 0.12
                    },
                    'trained_at': datetime.now().isoformat(),
                    'feature_columns': ['historical_sales', 'seasonality', 'market_trends'],
                    'target_columns': ['revenue_forecast', 'profit_forecast'],
                    'created_at': datetime.now().isoformat()
                }
            ]
        
        return Response(models_data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def get_predictions(request):
    """Get list of recent predictions"""
    try:
        predictions = Prediction.objects.all().order_by('-prediction_date')[:20]
        
        predictions_data = []
        for pred in predictions:
            predictions_data.append({
                'id': pred.id,
                'model_type': pred.model.model_type if pred.model else 'sales_forecast',
                'input_data': pred.input_data,
                'prediction_result': pred.prediction_result,
                'confidence_score': pred.confidence_score,
                'prediction_date': pred.prediction_date.isoformat(),
                'created_at': pred.prediction_date.isoformat()
            })
        
        # If no predictions exist, return mock data for development
        if not predictions_data:
            predictions_data = [
                {
                    'id': 1,
                    'model_type': 'sales_forecast',
                    'input_data': {'periods': 12, 'metric': 'revenue'},
                    'prediction_result': {'total_forecast': 15000000, 'growth_rate': 12.5},
                    'confidence_score': 0.85,
                    'prediction_date': datetime.now().isoformat(),
                    'created_at': datetime.now().isoformat()
                },
                {
                    'id': 2,
                    'model_type': 'sales_forecast',
                    'input_data': {'periods': 6, 'metric': 'profit'},
                    'prediction_result': {'total_forecast': 3000000, 'growth_rate': 8.2},
                    'confidence_score': 0.78,
                    'prediction_date': (datetime.now() - timedelta(days=1)).isoformat(),
                    'created_at': (datetime.now() - timedelta(days=1)).isoformat()
                }
            ]
        
        return Response(predictions_data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def get_model_performance(request, model_id):
    """Get performance metrics for a specific model"""
    try:
        model = MLModel.objects.get(id=model_id)
        
        # Get recent predictions
        recent_predictions = Prediction.objects.filter(
            model=model
        ).order_by('-prediction_date')[:10]
        
        predictions_data = []
        for pred in recent_predictions:
            predictions_data.append({
                'id': pred.id,
                'input_data': pred.input_data,
                'prediction_result': pred.prediction_result,
                'confidence_score': pred.confidence_score,
                'prediction_date': pred.prediction_date.isoformat()
            })
        
        # Get feature importance
        feature_importance = FeatureImportance.objects.filter(
            model=model
        ).order_by('importance_rank')
        
        features_data = []
        for feature in feature_importance:
            features_data.append({
                'feature_name': feature.feature_name,
                'importance_score': feature.importance_score,
                'importance_rank': feature.importance_rank
            })
        
        return Response({
            'model': {
                'id': model.id,
                'name': model.name,
                'model_type': model.model_type,
                'algorithm': model.algorithm,
                'performance_metrics': model.performance_metrics,
                'training_data_info': model.training_data_info
            },
            'recent_predictions': predictions_data,
            'feature_importance': features_data,
            'message': 'Model performance data retrieved successfully'
        })
        
    except MLModel.DoesNotExist:
        return Response(
            {'error': 'Model not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def get_analytics_dashboard(request):
    """Get analytics dashboard data"""
    try:
        # Get date range - respect configured cutoff date
        cutoff_date = get_cutoff_date()
        end_date = min(datetime(2024, 12, 31).date(), cutoff_date)
        start_date = end_date - timedelta(days=90)
        
        # Sales analytics
        recent_sales = Sale.objects.filter(
            sale_date__gte=start_date,
            sale_date__lte=end_date
        )
        
        sales_analytics = {
            'total_revenue': float(recent_sales.aggregate(
                total=Sum('revenue')
            )['total'] or 0),
            'total_profit': float(recent_sales.aggregate(
                total=Sum('expenses__net_profit')
            )['total'] or 0),
            'total_quantity': float(recent_sales.aggregate(
                total=Sum('quantity_kg')
            )['total'] or 0),
            'avg_sale_price': float(recent_sales.aggregate(
                avg=Avg('sale_price_per_kg')
            )['avg'] or 0),
            'total_sales': recent_sales.count()
        }
        
        # Project analytics
        recent_projects = Project.objects.filter(
            start_date__gte=start_date,
            start_date__lte=end_date
        )
        
        project_analytics = {
            'total_projects': recent_projects.count(),
            'avg_project_cost': float(recent_projects.aggregate(
                avg=Avg('cost_zar')
            )['avg'] or 0),
            'avg_project_duration': float(recent_projects.aggregate(
                avg=Avg('duration_days')
            )['avg'] or 0),
            'total_project_cost': float(recent_projects.aggregate(
                total=Sum('cost_zar')
            )['total'] or 0)
        }
        
        # Material status distribution
        material_distribution = recent_sales.values('material_status').annotate(
            count=Count('id'),
            total_revenue=Sum('revenue')
        )
        
        # Task type distribution
        task_distribution = recent_projects.values('task_type').annotate(
            count=Count('id'),
            avg_cost=Avg('cost_zar')
        )
        
        # Recent anomalies
        recent_anomalies = AnomalyDetection.objects.filter(
            detection_timestamp__gte=start_date
        ).order_by('-detection_timestamp')[:5]
        
        anomalies_data = []
        for anomaly in recent_anomalies:
            anomalies_data.append({
                'id': anomaly.id,
                'anomaly_type': anomaly.anomaly_type,
                'severity': anomaly.severity,
                'description': anomaly.description,
                'confidence_score': anomaly.confidence_score,
                'detection_timestamp': anomaly.detection_timestamp.isoformat()
            })
        
        # Recent predictions
        recent_predictions = Prediction.objects.filter(
            prediction_date__gte=start_date
        ).order_by('-prediction_date')[:10]
        
        predictions_data = []
        for pred in recent_predictions:
            predictions_data.append({
                'id': pred.id,
                'model_type': pred.model.model_type,
                'prediction_result': pred.prediction_result,
                'confidence_score': pred.confidence_score,
                'prediction_date': pred.prediction_date.isoformat()
            })
        
        return Response({
            'sales_analytics': sales_analytics,
            'project_analytics': project_analytics,
            'material_distribution': list(material_distribution),
            'task_distribution': list(task_distribution),
            'recent_anomalies': anomalies_data,
            'recent_predictions': predictions_data,
            'date_range': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat()
            },
            'message': 'Analytics dashboard data retrieved successfully'
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def get_scenarios(request):
    """Get list of what-if scenarios"""
    try:
        scenarios = WhatIfScenario.objects.filter(
            created_by=request.user
        ).order_by('-created_at')
        
        scenarios_data = []
        for scenario in scenarios:
            scenarios_data.append({
                'id': scenario.id,
                'name': scenario.name,
                'description': scenario.description,
                'scenario_parameters': scenario.scenario_parameters,
                'impact_analysis': scenario.impact_analysis,
                'created_at': scenario.created_at.isoformat()
            })
        
        return Response({
            'scenarios': scenarios_data,
            'total_scenarios': len(scenarios_data),
            'message': 'Scenarios retrieved successfully'
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([])  # Temporarily allow any access for development
def project_prediction(request):
    """
    Predict project cost and duration using ML model
    """
    try:
        # Get input parameters from request
        data = request.data
        
        # Extract parameters with new field names
        task_type = data.get('projectType', 'Loading')
        load_count = data.get('loadCount', 15)
        material_status = data.get('materialStatus', 'Uncrushed')
        start_date_str = data.get('startDate', datetime.now().strftime('%Y-%m-%d'))
        
        # Convert start date
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        
        # Create a new instance of the prediction service to ensure we get the latest version
        from .prediction_service import ProjectPredictionService
        prediction_service_instance = ProjectPredictionService()
        
        # Make predictions using the prediction service
        duration, cost = prediction_service_instance.predict_project(task_type, load_count, material_status, start_date)
        print(f"DEBUG: prediction_service_instance.predict_project returned: duration={duration}, cost={cost}")
        
        # Get historical statistics for confidence calculation
        historical_stats = prediction_service_instance.get_historical_stats(task_type, material_status)
        
        # Calculate confidence scores based on historical data
        duration_confidence = calculate_duration_confidence(duration, historical_stats)
        cost_confidence = calculate_cost_confidence(cost, historical_stats)
        
        # Calculate success probability based on historical data
        success_probability = calculate_success_probability(task_type, material_status, load_count)
        
        # Generate risk analysis based on actual database data
        risks = generate_risk_analysis(task_type, material_status, load_count, duration, cost)
        
        # Generate recommendations based on actual database data
        recommendations = generate_recommendations(task_type, material_status, load_count, duration, cost)
        
        # Generate real-time report when model is run
        try:
            from reporting.services import MLReportGenerator
            from django.contrib.auth.models import User
            
            report_generator = MLReportGenerator()
            # Get admin user for report generation since endpoint doesn't require auth
            user = User.objects.get(username='admin')
            report = report_generator.generate_project_cost_report(user)
            print(f"Real-time report generated: {report.name} (ID: {report.id})")
        except Exception as report_error:
            print(f"Failed to generate real-time report: {report_error}")
            import traceback
            traceback.print_exc()
        
        # Compute fractional duration and same-day end date when < 1 day
        from datetime import timedelta
        predicted_duration_days = round(float(duration), 1)
        add_days = 0 if predicted_duration_days < 1.0 else int(round(predicted_duration_days))
        predicted_end_date = (start_date + timedelta(days=add_days)).strftime('%Y-%m-%d')
        
        # Prepare response
        response_data = {
            'predictedDuration': predicted_duration_days,
            'predictedEndDate': predicted_end_date,
            'sameDay': predicted_duration_days < 1.0,
            'predictedCost': round(cost, 2),
            'durationConfidence': duration_confidence,
            'costConfidence': cost_confidence,
            'successProbability': success_probability,
            'risks': risks,
            'recommendations': recommendations,
            'inputParameters': {
                'taskType': task_type,
                'loadCount': load_count,
                'materialStatus': material_status,
                'startDate': start_date_str
            },
            'historicalStats': historical_stats
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': str(e),
            'message': 'Failed to generate predictions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def calculate_duration_confidence(predicted_duration, historical_stats):
    """Calculate confidence score for duration prediction"""
    if not historical_stats:
        return 75
    
    avg_duration = historical_stats['avg_duration']
    min_duration = historical_stats['min_duration']
    max_duration = historical_stats['max_duration']
    
    # Calculate how close the prediction is to historical average
    if avg_duration > 0:
        deviation = abs(predicted_duration - avg_duration) / avg_duration
        confidence = max(60, 95 - (deviation * 100))
    else:
        confidence = 75
    
    return round(confidence, 1)

def calculate_cost_confidence(predicted_cost, historical_stats):
    """Calculate confidence score for cost prediction"""
    if not historical_stats:
        return 70
    
    avg_cost = historical_stats['avg_cost']
    min_cost = historical_stats['min_cost']
    max_cost = historical_stats['max_cost']
    
    # Calculate how close the prediction is to historical average
    if avg_cost > 0:
        deviation = abs(predicted_cost - avg_cost) / avg_cost
        confidence = max(55, 90 - (deviation * 100))
    else:
        confidence = 70
    
    return round(confidence, 1)

def calculate_success_probability(task_type, material_status, load_count):
    """
    Calculate success probability based on historical data
    """
    try:
        # Get historical data from database
        historical_projects = Project.objects.filter(
            task_type=task_type,
            material_status=material_status
        )
        
        if historical_projects.exists():
            # Calculate success rate based on completed projects
            completed_projects = historical_projects.filter(status='completed')
            success_rate = (completed_projects.count() / historical_projects.count()) * 100
            
            # Adjust based on load count complexity
            if load_count > 15:
                success_rate *= 0.9  # Reduce probability for high load counts
            elif load_count < 5:
                success_rate *= 1.1  # Increase probability for low load counts
            
            return min(95, max(60, round(success_rate, 1)))
        else:
            # Default probabilities based on task type
            default_probabilities = {
                'Loading': 85,
                'Transport': 80,
                'Washing': 90,
                'Crushing': 75,
                'Weighing': 95,
                'Quality Testing': 88
            }
            return default_probabilities.get(task_type, 80)
            
    except Exception as e:
        print(f"Error calculating success probability: {e}")
        return 80

def generate_risk_analysis(task_type, material_status, load_count, duration, cost):
    """
    Generate risk analysis based on actual database data and project parameters
    """
    risks = []
    
    # Get historical data for comparison
    from projects.models import Project
    from sales.models import Sale, Expense
    
    # Get historical projects with similar parameters
    similar_projects = Project.objects.filter(
        task_type=task_type,
        material_status=material_status
    )
    
    # Get historical sales data
    recent_sales = Sale.objects.filter(
        material_status=material_status
    ).order_by('-sale_date')[:100]  # Last 100 sales
    
    # Duration risks based on historical data
    if similar_projects.exists():
        avg_duration = similar_projects.aggregate(avg=Avg('duration_days'))['avg'] or 0
        max_duration = similar_projects.aggregate(max=Max('duration_days'))['max'] or 0
        
        if duration > avg_duration * 1.5:
            risks.append({
                'factor': 'Extended Duration',
                'description': f'Predicted duration ({duration} days) is significantly higher than average ({avg_duration:.1f} days) for similar projects',
                'severity': 'high' if duration > max_duration else 'medium'
            })
        elif duration > avg_duration * 1.2:
            risks.append({
                'factor': 'Above Average Duration',
                'description': f'Predicted duration ({duration} days) is above average ({avg_duration:.1f} days) for similar projects',
                'severity': 'medium'
            })
    
    # Cost risks based on historical data
    if similar_projects.exists():
        avg_cost = similar_projects.aggregate(avg=Avg('cost_zar'))['avg'] or 0
        max_cost = similar_projects.aggregate(max=Max('cost_zar'))['max'] or 0
        
        if cost > avg_cost * 1.5:
            risks.append({
                'factor': 'High Cost Risk',
                'description': f'Predicted cost (R{cost:,.0f}) is significantly higher than average (R{avg_cost:,.0f}) for similar projects',
                'severity': 'high' if cost > max_cost else 'medium'
            })
        elif cost > avg_cost * 1.2:
            risks.append({
                'factor': 'Above Average Cost',
                'description': f'Predicted cost (R{cost:,.0f}) is above average (R{avg_cost:,.0f}) for similar projects',
                'severity': 'medium'
            })
    
    # Load count risks
    if similar_projects.exists():
        avg_load_count = similar_projects.aggregate(avg=Avg('load_count'))['avg'] or 0
        max_load_count = similar_projects.aggregate(max=Max('load_count'))['max'] or 0
        
        if load_count > avg_load_count * 2:
            risks.append({
                'factor': 'High Load Count',
                'description': f'Load count ({load_count}) is significantly higher than average ({avg_load_count:.1f}) for similar projects',
                'severity': 'high' if load_count > max_load_count else 'medium'
            })
        elif load_count > avg_load_count * 1.5:
            risks.append({
                'factor': 'Above Average Load Count',
                'description': f'Load count ({load_count}) is above average ({avg_load_count:.1f}) for similar projects',
                'severity': 'medium'
            })
    
    # Material status specific risks
    if material_status == 'Tailings':
        risks.append({
            'factor': 'Complex Material Processing',
            'description': 'Tailings processing requires special handling and may have higher failure rates',
            'severity': 'high'
        })
    elif material_status == 'Uncrushed':
        risks.append({
            'factor': 'Material Processing Complexity',
            'description': 'Uncrushed material requires additional processing steps',
            'severity': 'medium'
        })
    
    # Task type specific risks
    if task_type == 'Crushing':
        risks.append({
            'factor': 'Equipment Wear and Tear',
            'description': 'Crushing operations cause significant equipment wear and may require maintenance',
            'severity': 'medium'
        })
    elif task_type == 'Quality Testing':
        risks.append({
            'factor': 'Quality Standards Compliance',
            'description': 'Quality testing requires strict adherence to standards and may have rework risks',
            'severity': 'medium'
        })
    elif task_type == 'Transport':
        risks.append({
            'factor': 'Transportation Risks',
            'description': 'Transport operations are subject to external factors like weather and traffic',
            'severity': 'medium'
        })
    
    # Seasonal risks based on start date
    from datetime import datetime
    start_month = datetime.now().month
    if start_month in [12, 1, 2]:  # Summer months in South Africa
        risks.append({
            'factor': 'Seasonal Weather Impact',
            'description': 'Summer months may have weather-related delays and increased costs',
            'severity': 'low'
        })
    
    return risks

def generate_recommendations(task_type, material_status, load_count, duration, cost):
    """
    Generate recommendations based on actual database data and project parameters
    """
    recommendations = []
    
    # Get historical data for comparison
    from projects.models import Project
    from sales.models import Sale, Expense
    
    # Get historical projects with similar parameters
    similar_projects = Project.objects.filter(
        task_type=task_type,
        material_status=material_status
    )
    
    # Duration-based recommendations
    if similar_projects.exists():
        avg_duration = similar_projects.aggregate(avg=Avg('duration_days'))['avg'] or 0
        
        if duration > avg_duration * 1.3:
            recommendations.append({
                'title': 'Consider Project Phasing',
                'description': f'Break down the project into smaller phases to reduce risk. Current prediction: {duration} days vs average: {avg_duration:.1f} days',
                'impact': 'Reduce duration risk by 20-30%'
            })
    
    # Cost-based recommendations
    if similar_projects.exists():
        avg_cost = similar_projects.aggregate(avg=Avg('cost_zar'))['avg'] or 0
        
        if cost > avg_cost * 1.3:
            recommendations.append({
                'title': 'Optimize Resource Allocation',
                'description': f'Review resource allocation to reduce costs. Current prediction: R{cost:,.0f} vs average: R{avg_cost:,.0f}',
                'impact': 'Potential 15-25% cost reduction'
            })
    
    # Load count recommendations
    if similar_projects.exists():
        avg_load_count = similar_projects.aggregate(avg=Avg('load_count'))['avg'] or 0
        
        if load_count > avg_load_count * 1.5:
            recommendations.append({
                'title': 'Implement Batch Processing',
                'description': f'Process loads in batches to improve efficiency. Current load count: {load_count} vs average: {avg_load_count:.1f}',
                'impact': 'Improve efficiency by 10-15%'
            })
    
    # Material-specific recommendations
    if material_status == 'Tailings':
        recommendations.append({
            'title': 'Enhanced Safety Protocols',
            'description': 'Implement additional safety measures for tailings processing',
            'impact': 'Reduce safety incidents and improve compliance'
        })
        recommendations.append({
            'title': 'Specialized Equipment',
            'description': 'Ensure specialized equipment is available for tailings processing',
            'impact': 'Improve processing efficiency and reduce delays'
        })
    elif material_status == 'Uncrushed':
        recommendations.append({
            'title': 'Pre-processing Planning',
            'description': 'Plan for additional processing steps required for uncrushed material',
            'impact': 'Reduce processing time and improve quality'
        })
    
    # Task type specific recommendations
    if task_type == 'Crushing':
        recommendations.append({
            'title': 'Equipment Maintenance Schedule',
            'description': 'Schedule preventive maintenance for crushing equipment',
            'impact': 'Reduce equipment downtime and improve reliability'
        })
        recommendations.append({
            'title': 'Spare Parts Inventory',
            'description': 'Ensure adequate spare parts inventory for crushing operations',
            'impact': 'Minimize equipment downtime'
        })
    elif task_type == 'Quality Testing':
        recommendations.append({
            'title': 'Quality Control Procedures',
            'description': 'Establish strict quality control procedures and checkpoints',
            'impact': 'Reduce rework and improve customer satisfaction'
        })
        recommendations.append({
            'title': 'Staff Training',
            'description': 'Ensure staff are properly trained on quality testing procedures',
            'impact': 'Improve accuracy and reduce errors'
        })
    elif task_type == 'Transport':
        recommendations.append({
            'title': 'Route Optimization',
            'description': 'Optimize transport routes to reduce time and fuel costs',
            'impact': 'Reduce transport costs by 10-20%'
        })
        recommendations.append({
            'title': 'Weather Monitoring',
            'description': 'Monitor weather conditions and plan for potential delays',
            'impact': 'Reduce weather-related delays'
        })
    elif task_type == 'Washing':
        recommendations.append({
            'title': 'Water Management',
            'description': 'Implement efficient water management and recycling systems',
            'impact': 'Reduce water costs and environmental impact'
        })
    elif task_type == 'Weighing':
        recommendations.append({
            'title': 'Calibration Schedule',
            'description': 'Ensure weighing equipment is properly calibrated',
            'impact': 'Improve accuracy and reduce measurement errors'
        })
    
    # General recommendations based on historical success
    if similar_projects.exists():
        completed_projects = similar_projects.filter(status='completed')
        if completed_projects.exists():
            success_rate = (completed_projects.count() / similar_projects.count()) * 100
            if success_rate < 80:
                recommendations.append({
                    'title': 'Enhanced Project Monitoring',
                    'description': f'Implement enhanced monitoring for this project type (success rate: {success_rate:.1f}%)',
                    'impact': 'Improve project success rate'
                })
    
    # Always include general recommendations
    recommendations.append({
        'title': 'Regular Progress Monitoring',
        'description': 'Set up weekly progress reviews to track project status',
        'impact': 'Early identification of issues and better project control'
    })
    
    recommendations.append({
        'title': 'Stakeholder Communication',
        'description': 'Maintain regular communication with all stakeholders',
        'impact': 'Improved project coordination and stakeholder satisfaction'
    })
    
    return recommendations


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def get_ml_reports(request):
    """Get available ML model reports"""
    try:
        # Get date range - respect configured cutoff date
        cutoff_date = get_cutoff_date()
        end_date = min(datetime(2024, 12, 31).date(), cutoff_date)
        start_date = end_date - timedelta(days=90)
        
        # Get sales data
        recent_sales = Sale.objects.filter(
            sale_date__gte=start_date,
            sale_date__lte=end_date
        )
        
        # Get project data
        recent_projects = Project.objects.filter(
            start_date__gte=start_date,
            start_date__lte=end_date
        )
        
        # Generate report summaries with dates aligned to 2024 data
        base_date = datetime(2024, 12, 31, 23, 59, 59)  # End of 2024
        current_time = datetime.now().time()  # Current time of day
        
        reports = [
            {
                'id': 1,
                'name': 'Sales Forecasting Report',
                'description': 'ML-powered sales predictions and trend analysis',
                'type': 'ML Analytics',
                'format': 'PDF/CSV',
                'status': 'completed',
                'createdAt': datetime.combine(base_date.date(), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'createdBy': request.user.username if request.user.is_authenticated else 'System',
                'lastRun': datetime.combine(base_date.date(), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'size': '1.2 MB',
                'downloads': 12,
                'data_points': recent_sales.count(),
                'model_type': 'Random Forest + LSTM'
            },
            {
                'id': 2,
                'name': 'Project Cost Prediction Report',
                'description': 'Machine learning cost estimation and optimization insights',
                'type': 'ML Analytics',
                'format': 'PDF/CSV',
                'status': 'completed',
                'createdAt': datetime.combine(base_date.date() - timedelta(days=1), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'createdBy': request.user.username if request.user.is_authenticated else 'System',
                'lastRun': datetime.combine(base_date.date() - timedelta(hours=6), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'size': '856 KB',
                'downloads': 8,
                'data_points': recent_projects.count(),
                'model_type': 'Gradient Boosting'
            },
            {
                'id': 3,
                'name': 'Chrome Ore Price Analysis',
                'description': 'Market price predictions and volatility analysis',
                'type': 'ML Analytics',
                'format': 'PDF/CSV',
                'status': 'completed',
                'createdAt': datetime.combine(base_date.date() - timedelta(days=2), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'createdBy': request.user.username if request.user.is_authenticated else 'System',
                'lastRun': datetime.combine(base_date.date() - timedelta(days=1), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'size': '2.1 MB',
                'downloads': 15,
                'data_points': 120,
                'model_type': 'Time Series Analysis'
            },
            {
                'id': 4,
                'name': 'Customer Segmentation Report',
                'description': 'AI-driven customer behavior analysis and segmentation',
                'type': 'ML Analytics',
                'format': 'PDF/CSV',
                'status': 'generating',
                'createdAt': datetime.combine(base_date.date(), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'createdBy': request.user.username if request.user.is_authenticated else 'System',
                'lastRun': datetime.combine(base_date.date(), current_time).strftime('%Y-%m-%d %H:%M:%S'),
                'size': '0 MB',
                'downloads': 0,
                'data_points': 0,
                'model_type': 'K-Means Clustering'
            }
        ]
        
        # Calculate summary statistics
        total_reports = len(reports)
        completed_reports = len([r for r in reports if r['status'] == 'completed'])
        scheduled_reports = 2  # Mock scheduled reports
        total_downloads = sum(r['downloads'] for r in reports)
        
        return Response({
            'reports': reports,
            'summary': {
                'totalReports': total_reports,
                'completed': completed_reports,
                'scheduled': scheduled_reports,
                'downloads': total_downloads
            }
        })
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([])  # Temporarily allow any access for development
def download_ml_report(request, report_id, format_type):
    """Download ML model report in CSV or PDF format"""
    try:
        # Get date range - respect configured cutoff date
        cutoff_date = get_cutoff_date()
        end_date = min(datetime(2024, 12, 31).date(), cutoff_date)
        start_date = end_date - timedelta(days=90)
        
        # Get sales data
        recent_sales = Sale.objects.filter(
            sale_date__gte=start_date,
            sale_date__lte=end_date
        ).values('sale_date', 'revenue', 'quantity_kg', 'sale_price_per_kg', 'material_status')
        
        # Get project data
        recent_projects = Project.objects.filter(
            start_date__gte=start_date,
            start_date__lte=end_date
        ).values('name', 'start_date', 'end_date', 'cost_zar', 'duration_days', 'status')
        
        if format_type.lower() == 'csv':
            return generate_csv_report(report_id, recent_sales, recent_projects)
        elif format_type.lower() == 'pdf':
            return generate_pdf_report(report_id, recent_sales, recent_projects)
        else:
            return Response(
                {'error': 'Invalid format. Use CSV or PDF'},
                status=status.HTTP_400_BAD_REQUEST
            )
            
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def generate_csv_report(report_id, sales_data, projects_data):
    """Generate CSV report"""
    # Use 2024 date for consistency with data
    report_date = datetime(2024, 12, 31, 23, 59, 59)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="ml_report_{report_id}_{report_date.strftime("%Y%m%d")}.csv"'
    
    writer = csv.writer(response)
    
    if report_id == 1:  # Sales Forecasting Report
        writer.writerow(['Sales Forecasting Report', 'Generated:', report_date.strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        writer.writerow(['Date', 'Revenue (ZAR)', 'Quantity (kg)', 'Price per kg', 'Material Status'])
        
        for sale in sales_data:
            writer.writerow([
                sale['sale_date'],
                sale['revenue'],
                sale['quantity_kg'],
                sale['sale_price_per_kg'],
                sale['material_status']
            ])
            
    elif report_id == 2:  # Project Cost Prediction Report
        writer.writerow(['Project Cost Prediction Report', 'Generated:', report_date.strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        writer.writerow(['Project Name', 'Start Date', 'End Date', 'Cost (ZAR)', 'Duration (Days)', 'Status'])
        
        for project in projects_data:
            writer.writerow([
                project['name'],
                project['start_date'],
                project['end_date'],
                project['cost_zar'],
                project['duration_days'],
                project['status']
            ])
    
    return response


def generate_pdf_report(report_id, sales_data, projects_data):
    """Generate PDF report"""
    # Use 2024 date for consistency with data
    report_date = datetime(2024, 12, 31, 23, 59, 59)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ml_report_{report_id}_{report_date.strftime("%Y%m%d")}.pdf"'
    
    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1  # Center alignment
    )
    
    if report_id == 1:
        title = Paragraph("Sales Forecasting Report", title_style)
        story.append(title)
        
        # Summary
        story.append(Paragraph(f"Generated: {report_date.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Data table
        data = [['Date', 'Revenue (ZAR)', 'Quantity (kg)', 'Price per kg', 'Material Status']]
        for sale in sales_data[:20]:  # Limit to first 20 records
            data.append([
                str(sale['sale_date']),
                f"R{sale['revenue']:,.2f}",
                f"{sale['quantity_kg']:,.0f}",
                f"R{sale['sale_price_per_kg']:.2f}",
                sale['material_status']
            ])
            
    elif report_id == 2:
        title = Paragraph("Project Cost Prediction Report", title_style)
        story.append(title)
        
        # Summary
        story.append(Paragraph(f"Generated: {report_date.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Data table
        data = [['Project Name', 'Start Date', 'End Date', 'Cost (ZAR)', 'Duration (Days)', 'Status']]
        for project in projects_data[:20]:  # Limit to first 20 records
            data.append([
                project['name'],
                str(project['start_date']),
                str(project['end_date']),
                f"R{project['cost_zar']:,.2f}",
                str(project['duration_days']),
                project['status']
            ])
    
    # Create table
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(table)
    doc.build(story)
    
    return response


@api_view(['GET', 'POST'])
@permission_classes([])  # Temporarily allow any access for development
def export_forecast_pdf(request):
    """Export sales forecast as PDF with visualizations"""
    try:
        # Get forecast parameters
        if request.method == 'GET':
            periods = int(request.GET.get('periods', 12))
        else:  # POST
            periods = int(request.data.get('periods', 12))
        
        if periods <= 0 or periods > 24:
            return Response(
                {'error': 'Periods must be between 1 and 24'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get enhanced forecast data
        from .services import EnhancedSalesForecastingService
        from .pdf_generator import SalesForecastPDFGenerator
        
        forecast_service = EnhancedSalesForecastingService()
        result = forecast_service.forecast_sales_with_analysis(periods, request.user)
        
        if isinstance(result, tuple):
            data, error = result
            if error:
                return Response(
                    {'error': error},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        else:
            data = result
        
        if not data or 'forecast' not in data:
            return Response(
                {'error': 'No forecast data available'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Generate PDF with visualizations
        pdf_generator = SalesForecastPDFGenerator()
        pdf_path = pdf_generator.generate_forecast_pdf(
            data, 
            analysis_data=data.get('analysis'),
            output_path=None
        )
        
        # Read the generated PDF file
        with open(pdf_path, 'rb') as pdf_file:
            pdf_content = pdf_file.read()
        
        # Clean up temporary files
        pdf_generator.cleanup()
        
        # Create HTTP response
        response = HttpResponse(pdf_content, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="sales_forecast_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
        
        return response
        
    except Exception as e:
        return Response(
            {'error': f'Failed to generate PDF report: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

