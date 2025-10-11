"""
Django REST API Views for Customer Churn Prediction
Provides endpoints for churn prediction and model management
"""

import json
import logging
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
import joblib
import numpy as np

from .models import ChurnPrediction, ChurnModelMetrics, CustomerRetentionAction, ChurnAlert
from .serializers import (
    ChurnPredictionSerializer, ChurnPredictionListSerializer, ChurnModelMetricsSerializer,
    CustomerRetentionActionSerializer, ChurnAlertSerializer, ChurnPredictionRequestSerializer,
    BatchPredictionRequestSerializer, ModelRetrainRequestSerializer, ChurnDashboardSerializer,
    RetentionActionRequestSerializer, AlertUpdateSerializer
)

# Import the churn prediction service
try:
    from .churn_service import ChurnModel, ChurnConfig, predict_customers
    CHURN_SERVICE_AVAILABLE = True
except ImportError as e:
    logging.warning(f"Churn service not available: {e}")
    CHURN_SERVICE_AVAILABLE = False

logger = logging.getLogger(__name__)

# Global model instance (in production, use proper model management)
_model_instance = None
_model_config = None

def get_model_instance():
    """Get or load the churn prediction model"""
    global _model_instance, _model_config
    
    if not CHURN_SERVICE_AVAILABLE:
        raise Exception("Churn prediction service not available")
    
    if _model_instance is None:
        try:
            config = ChurnConfig()
            _model_instance = ChurnModel(config)
            # Try to load from the churn_prediction app directory
            import os
            base_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(base_dir, 'churn_model.joblib')
            scaler_path = os.path.join(base_dir, 'scaler.joblib')
            features_path = os.path.join(base_dir, 'churn_features.json')
            
            _model_instance.load_model(model_path, scaler_path, features_path)
            _model_config = config
            logger.info("Churn model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load churn model: {str(e)}")
            raise
    
    return _model_instance, _model_config

@api_view(['POST'])
@permission_classes([AllowAny])  # Temporarily allow any access for testing
def predict_churn(request):
    """
    Predict churn for specific customers
    """
    try:
        serializer = ChurnPredictionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        customer_ids = data['customer_ids']
        as_of_date = data.get('as_of_date', datetime(2024, 5, 31).date())
        include_recommendations = data.get('include_recommendations', True)
        
        # Validate that customer IDs exist in the data
        import os
        import pandas as pd
        data_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'menilinks_combined_profit_expense_data.csv')
        
        try:
            df = pd.read_csv(data_path)
            available_customers = df['Customer'].unique().tolist()
            
            # Check if requested customers exist in the data
            missing_customers = [cid for cid in customer_ids if cid not in available_customers]
            if missing_customers:
                return Response({
                    'error': f'Customer(s) not found in training data: {missing_customers}',
                    'available_customers': available_customers[:10],  # Show first 10 available customers
                    'details': 'Please use customer names that exist in the training data.'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Error reading customer data: {str(e)}")
            return Response({
                'error': 'Could not validate customer data',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        if not CHURN_SERVICE_AVAILABLE:
            # Graceful fallback: return simple heuristic predictions from CSV
            import os
            import pandas as pd
            try:
                project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                data_path = os.path.join(project_root, 'ml_models', 'data', 'menilinks_combined_profit_expense_data_augmented.csv')
                df = pd.read_csv(data_path)
                results = []
                now_iso = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')
                for cid in customer_ids:
                    # Heuristic: default medium risk with 0.35 prob; bump if customer not found
                    exists = (df['Customer'] == cid).any() if 'Customer' in df.columns else False
                    churn_probability = 0.5 if not exists else 0.35
                    risk_segment = 'High' if churn_probability >= 0.7 else ('Medium' if churn_probability >= 0.4 else 'Low')
                    results.append({
                        'customer_id': cid,
                        'churn_probability': round(float(churn_probability), 2),
                        'risk_segment': risk_segment,
                        'predicted_volume_change_pct': -35.0 if risk_segment != 'Low' else -10.0,
                        'top_drivers': [],
                        'recommendations': [
                            {
                                'action': 'Proactive outreach with retention offer',
                                'estimated_cost_zar': 20000,
                                'expected_recovered_revenue_zar': 120000
                            }
                        ],
                        'model_version': 'fallback_v1',
                        'confidence': 0.7,
                        'timestamp': now_iso
                    })
                return Response(results, status=status.HTTP_200_OK)
            except Exception as fallback_e:
                logger.error(f"Fallback churn prediction failed: {fallback_e}")
                return Response(
                    {'error': 'Churn prediction service not available', 'details': str(fallback_e)}, 
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
        
        # Get model instance
        model_instance, config = get_model_instance()
        
        # Make predictions with better error handling
        try:
            # Get the data path for the training data
            import os
            base_dir = os.path.dirname(os.path.abspath(__file__))
            # Use the correct customer sales data file in the churn_prediction directory
            data_path = os.path.join(base_dir, 'menilinks_combined_profit_expense_data.csv')
            
            predictions = predict_customers(data_path, customer_ids, as_of_date.strftime('%Y-%m-%d'))
        except Exception as e:
            logger.error(f"Error in predict_customers: {str(e)}")
            # Return a more helpful error message
            return Response({
                'error': f'Prediction failed: {str(e)}',
                'details': 'This usually means the customer data is not available or the model cannot process the request. Try using existing customers from the database.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Save predictions to database
        saved_predictions = []
        for pred in predictions:
            # Handle None values for numeric fields
            predicted_volume_change_pct = pred.get('predicted_volume_change_pct')
            if predicted_volume_change_pct is None:
                predicted_volume_change_pct = 0.0
                
            current_revenue = pred.get('current_revenue')
            if current_revenue is None:
                current_revenue = 0.0
                
            potential_lost_revenue = pred.get('potential_lost_revenue')
            if potential_lost_revenue is None:
                potential_lost_revenue = 0.0
                
            retention_cost_estimate = pred.get('retention_cost_estimate')
            if retention_cost_estimate is None:
                retention_cost_estimate = 0.0
                
            roi_estimate = pred.get('roi_estimate')
            if roi_estimate is None:
                roi_estimate = 0.0
            
            churn_prediction = ChurnPrediction.objects.create(
                customer_id=pred['customer_id'],  # This is now the customer name
                customer_name=pred['customer_id'],  # Use customer_id as customer_name since it's the name
                churn_probability=pred['churn_probability'],
                risk_segment=pred['risk_segment'].lower(),
                predicted_volume_change_pct=predicted_volume_change_pct,
                confidence_score=pred.get('confidence', 0.0),
                top_drivers=pred.get('top_drivers', []),
                recommendations=pred.get('recommendations', []) if include_recommendations else [],
                model_version=pred.get('model_version', 'churn_rf_v1.0'),
                as_of_date=as_of_date,
                current_revenue=current_revenue,
                potential_lost_revenue=potential_lost_revenue,
                retention_cost_estimate=retention_cost_estimate,
                roi_estimate=roi_estimate
            )
            saved_predictions.append(churn_prediction)
        
        # Generate real-time report when churn prediction model is run
        try:
            from reporting.services import MLReportGenerator
            report_generator = MLReportGenerator()
            user = request.user if hasattr(request, 'user') and request.user.is_authenticated else None
            report = report_generator.generate_churn_analysis_report(user)
            print(f"Real-time churn analysis report generated: {report.name} (ID: {report.id})")
        except Exception as report_error:
            print(f"Failed to generate real-time churn analysis report: {report_error}")
        
        # Serialize and return results
        serializer = ChurnPredictionSerializer(saved_predictions, many=True)
        return Response({
            'predictions': serializer.data,
            'summary': {
                'total_predicted': len(saved_predictions),
                'high_risk_count': len([p for p in saved_predictions if p.is_high_risk]),
                'average_probability': sum(p.churn_probability for p in saved_predictions) / len(saved_predictions)
            }
        })
        
    except Exception as e:
        logger.error(f"Error in predict_churn: {str(e)}")
        return Response(
            {'error': f'Prediction failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([AllowAny])  # Allow public access for development
def predict_churn_batch(request):
    """
    Batch predict churn from uploaded CSV file
    """
    try:
        serializer = BatchPredictionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        uploaded_file = data['file']
        as_of_date = data.get('as_of_date', datetime(2024, 5, 31).date())
        model_version = data.get('model_version')
        
        # Save uploaded file temporarily
        file_path = default_storage.save(f'temp_uploads/{uploaded_file.name}', ContentFile(uploaded_file.read()))
        
        try:
            # Read CSV file
            df = pd.read_csv(default_storage.path(file_path))
            
            # Extract customer IDs
            if 'Customer' in df.columns:
                customer_ids = df['Customer'].unique().tolist()
            elif 'customer_id' in df.columns:
                customer_ids = df['customer_id'].unique().tolist()
            else:
                return Response(
                    {'error': 'CSV must contain "Customer" or "customer_id" column'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Make predictions
            if not CHURN_SERVICE_AVAILABLE:
                return Response(
                    {'error': 'Churn prediction service not available'}, 
                    status=status.HTTP_503_SERVICE_UNAVAILABLE
                )
            
            model_instance, config = get_model_instance()
            predictions = predict_customers(customer_ids, as_of_date.strftime('%Y-%m-%d'))
            
            # Save predictions
            saved_predictions = []
            for pred in predictions:
                churn_prediction = ChurnPrediction.objects.create(
                    customer_id=pred['customer_id'],
                    customer_name=pred.get('customer_name', ''),
                    churn_probability=pred['churn_probability'],
                    risk_segment=pred['risk_segment'].lower(),
                    predicted_volume_change_pct=pred['predicted_volume_change_pct'],
                    confidence_score=pred.get('confidence', 0.0),
                    top_drivers=pred.get('top_drivers', []),
                    recommendations=pred.get('recommendations', []),
                    model_version=model_version or pred.get('model_version', 'churn_rf_v1.0'),
                    as_of_date=as_of_date,
                    current_revenue=pred.get('current_revenue'),
                    potential_lost_revenue=pred.get('potential_lost_revenue'),
                    retention_cost_estimate=pred.get('retention_cost_estimate'),
                    roi_estimate=pred.get('roi_estimate')
                )
                saved_predictions.append(churn_prediction)
            
            # Clean up uploaded file
            default_storage.delete(file_path)
            
            return Response({
                'message': f'Successfully predicted churn for {len(saved_predictions)} customers',
                'total_predicted': len(saved_predictions),
                'high_risk_count': len([p for p in saved_predictions if p.is_high_risk])
            })
            
        except Exception as e:
            # Clean up uploaded file on error
            default_storage.delete(file_path)
            raise e
            
    except Exception as e:
        logger.error(f"Error in predict_churn_batch: {str(e)}")
        return Response(
            {'error': f'Batch prediction failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([AllowAny])  # Temporarily allow any access for testing
def churn_dashboard(request):
    """
    Get churn prediction dashboard data
    """
    try:
        # Get recent predictions (last 30 days)
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_predictions = ChurnPrediction.objects.filter(
            prediction_date__gte=thirty_days_ago
        ).order_by('-prediction_date')[:10]
        
        # Calculate summary statistics
        total_customers = ChurnPrediction.objects.count()
        high_risk_customers = ChurnPrediction.objects.filter(risk_segment__in=['high', 'critical']).count()
        medium_risk_customers = ChurnPrediction.objects.filter(risk_segment='medium').count()
        low_risk_customers = ChurnPrediction.objects.filter(risk_segment='low').count()
        
        avg_probability = ChurnPrediction.objects.aggregate(Avg('churn_probability'))['churn_probability__avg'] or 0
        total_revenue_at_risk = ChurnPrediction.objects.aggregate(Sum('potential_lost_revenue'))['potential_lost_revenue__sum'] or 0
        
        # Risk distribution
        risk_distribution = {
            'low': low_risk_customers,
            'medium': medium_risk_customers,
            'high': high_risk_customers,
            'critical': ChurnPrediction.objects.filter(risk_segment='critical').count()
        }
        
        # Get latest model metrics
        latest_metrics = ChurnModelMetrics.objects.order_by('-training_date').first()
        
        # Top risk factors (from recent predictions)
        top_risk_factors = []
        if recent_predictions.exists():
            all_drivers = []
            for pred in recent_predictions:
                if pred.top_drivers and isinstance(pred.top_drivers, list):
                    all_drivers.extend(pred.top_drivers)
                elif pred.top_drivers and isinstance(pred.top_drivers, str):
                    # Handle case where top_drivers might be stored as a string
                    try:
                        import json
                        drivers_list = json.loads(pred.top_drivers)
                        if isinstance(drivers_list, list):
                            all_drivers.extend(drivers_list)
                    except (json.JSONDecodeError, TypeError):
                        # Skip if can't parse
                        continue
            
            # Count frequency of risk factors
            factor_counts = {}
            for driver in all_drivers:
                if isinstance(driver, dict):
                    factor = driver.get('feature', '')
                    if factor:
                        factor_counts[factor] = factor_counts.get(factor, 0) + 1
                elif isinstance(driver, str):
                    # Handle case where driver might be a string
                    factor_counts[driver] = factor_counts.get(driver, 0) + 1
            
            top_risk_factors = sorted(factor_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        dashboard_data = {
            'total_customers': total_customers,
            'high_risk_customers': high_risk_customers,
            'medium_risk_customers': medium_risk_customers,
            'low_risk_customers': low_risk_customers,
            'average_churn_probability': round(avg_probability, 3),
            'total_potential_revenue_at_risk': float(total_revenue_at_risk) if total_revenue_at_risk else 0,
            'recent_predictions': ChurnPredictionListSerializer(recent_predictions, many=True).data,
            'risk_distribution': risk_distribution,
            'top_risk_factors': top_risk_factors,
            'model_performance': ChurnModelMetricsSerializer(latest_metrics).data if latest_metrics else None
        }
        
        return Response(dashboard_data)
        
    except Exception as e:
        logger.error(f"Error in churn_dashboard: {str(e)}")
        return Response(
            {'error': f'Dashboard data retrieval failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([AllowAny])  # Allow public access for development
def retrain_model(request):
    """
    Retrain the churn prediction model
    """
    try:
        serializer = ModelRetrainRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        if not CHURN_SERVICE_AVAILABLE:
            return Response(
                {'error': 'Churn prediction service not available'}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        data = serializer.validated_data
        data_path = data['data_path']
        as_of_date = data.get('as_of_date', datetime(2024, 5, 31).date())
        model_version = data.get('model_version', f'churn_rf_v{datetime.now().strftime("%Y%m%d")}')
        config_overrides = data.get('config_overrides', {})
        
        # Import training function
        from .train_churn_model import main as train_model
        
        # Train the model
        results = train_model(
            data_path=data_path,
            as_of_date=as_of_date.strftime('%Y-%m-%d'),
            model_version=model_version,
            config_overrides=config_overrides
        )
        
        # Save model metrics
        ChurnModelMetrics.objects.create(
            model_version=model_version,
            training_date=timezone.now(),
            auc_score=results.get('final_auc', 0.0),
            precision=results.get('precision', 0.0),
            recall=results.get('recall', 0.0),
            f1_score=results.get('f1_score', 0.0),
            total_customers=results.get('total_customers', 0),
            high_risk_customers=results.get('high_risk_customers', 0),
            predicted_churn_rate=results.get('predicted_churn_rate', 0.0),
            feature_importance=results.get('feature_importance', {}),
            config=config_overrides
        )
        
        # Reset global model instance to force reload
        global _model_instance
        _model_instance = None
        
        return Response({
            'message': 'Model retrained successfully',
            'model_version': model_version,
            'performance': {
                'auc_score': results.get('final_auc', 0.0),
                'precision': results.get('precision', 0.0),
                'recall': results.get('recall', 0.0),
                'f1_score': results.get('f1_score', 0.0)
            }
        })
        
    except Exception as e:
        logger.error(f"Error in retrain_model: {str(e)}")
        return Response(
            {'error': f'Model retraining failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def churn_metrics(request):
    """
    Get churn model performance metrics
    """
    try:
        metrics = ChurnModelMetrics.objects.order_by('-training_date')
        serializer = ChurnModelMetricsSerializer(metrics, many=True)
        return Response(serializer.data)
    except Exception as e:
        logger.error(f"Error in churn_metrics: {str(e)}")
        return Response(
            {'error': f'Metrics retrieval failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def retrain_model(request):
    """
    Retrain the churn prediction model
    """
    try:
        serializer = ModelRetrainRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        if not CHURN_SERVICE_AVAILABLE:
            return Response(
                {'error': 'Churn prediction service not available'}, 
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        
        data = serializer.validated_data
        data_path = data['data_path']
        as_of_date = data.get('as_of_date', datetime(2024, 5, 31).date())
        model_version = data.get('model_version', f'churn_rf_v{datetime.now().strftime("%Y%m%d")}')
        config_overrides = data.get('config_overrides', {})
        
        # Import training function
        from .train_churn_model import main as train_model
        
        # Train the model
        results = train_model(
            data_path=data_path,
            as_of_date=as_of_date.strftime('%Y-%m-%d'),
            model_version=model_version,
            config_overrides=config_overrides
        )
        
        # Save model metrics
        ChurnModelMetrics.objects.create(
            model_version=model_version,
            training_date=timezone.now(),
            auc_score=results.get('final_auc', 0.0),
            precision=results.get('precision', 0.0),
            recall=results.get('recall', 0.0),
            f1_score=results.get('f1_score', 0.0),
            total_customers=results.get('total_customers', 0),
            high_risk_customers=results.get('high_risk_customers', 0),
            predicted_churn_rate=results.get('predicted_churn_rate', 0.0),
            feature_importance=results.get('feature_importance', {}),
            config=config_overrides
        )
        
        # Reset global model instance to force reload
        global _model_instance
        _model_instance = None
        
        return Response({
            'message': 'Model retrained successfully',
            'model_version': model_version,
            'performance': {
                'auc_score': results.get('final_auc', 0.0),
                'precision': results.get('precision', 0.0),
                'recall': results.get('recall', 0.0),
                'f1_score': results.get('f1_score', 0.0)
            }
        })
        
    except Exception as e:
        logger.error(f"Error in retrain_model: {str(e)}")
        return Response(
            {'error': f'Model retraining failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def churn_metrics(request):
    """
    Get churn model performance metrics
    """
    try:
        metrics = ChurnModelMetrics.objects.order_by('-training_date')
        serializer = ChurnModelMetricsSerializer(metrics, many=True)
        return Response(serializer.data)
    except Exception as e:
        logger.error(f"Error in churn_metrics: {str(e)}")
        return Response(
            {'error': f'Metrics retrieval failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([AllowAny])  # Temporarily allow any access for testing
def get_customers(request):
    """
    Get all customers for dropdown selection from sales data CSV
    """
    try:
        import pandas as pd
        import os
        
        # Read the CSV file
        csv_path = os.path.join(os.path.dirname(__file__), 'menilinks_combined_profit_expense_data.csv')
        df = pd.read_csv(csv_path)
        
        # Get unique customers with their transaction counts and revenue
        customers_data = df.groupby('Customer').agg({
            'Revenue': 'sum',
            'Sale_Date': 'max'
        }).reset_index()
        
        # Add transaction count
        customers_data['transaction_count'] = df.groupby('Customer').size().values
        customers_data.columns = ['customer', 'total_revenue', 'last_transaction', 'transaction_count']
        customers_data = customers_data.sort_values('customer')
        
        customer_list = [
            {
                'id': customer_data['customer'],  # Use customer name as ID
                'name': customer_data['customer'],
                'display_name': customer_data['customer'],
                'transaction_count': int(customer_data['transaction_count']),
                'total_revenue': float(customer_data['total_revenue']),
                'last_transaction': customer_data['last_transaction']
            }
            for _, customer_data in customers_data.iterrows()
        ]
        
        return Response({
            'customers': customer_list,
            'total': len(customer_list)
        })
    except Exception as e:
        logger.error(f"Error fetching customers: {str(e)}")
        return Response(
            {'error': f'Failed to fetch customers: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([AllowAny])  # Allow public access for health check
def health_check(request):
    """
    Health check endpoint for churn prediction service
    """
    try:
        if not CHURN_SERVICE_AVAILABLE:
            return Response({
                'status': 'unavailable',
                'message': 'Churn prediction service not available'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        # Try to load model
        model_instance, config = get_model_instance()
        
        return Response({
            'status': 'healthy',
            'message': 'Churn prediction service is operational',
            'model_version': getattr(model_instance, 'model_version', 'unknown'),
            'last_training': ChurnModelMetrics.objects.order_by('-training_date').first().training_date if ChurnModelMetrics.objects.exists() else None
        })
    except Exception as e:
        return Response({
            'status': 'unhealthy',
            'message': f'Service error: {str(e)}'
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_alert_status(request, alert_id):
    """
    Update alert read/resolved status
    """
    try:
        alert = ChurnAlert.objects.get(id=alert_id)
        serializer = AlertUpdateSerializer(data=request.data, partial=True)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        if 'is_read' in data:
            alert.is_read = data['is_read']
            if data['is_read']:
                alert.read_by = request.user
                alert.read_at = timezone.now()
        
        if 'is_resolved' in data:
            alert.is_resolved = data['is_resolved']
            if data['is_resolved']:
                alert.resolved_by = request.user
                alert.resolved_at = timezone.now()
        
        alert.save()
        
        return Response(ChurnAlertSerializer(alert).data)
        
    except ChurnAlert.DoesNotExist:
        return Response({'error': 'Alert not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error updating alert status: {str(e)}")
        return Response(
            {'error': f'Update failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

class ChurnPredictionViewSet(ModelViewSet):
    """ViewSet for managing churn predictions"""
    
    queryset = ChurnPrediction.objects.all()
    serializer_class = ChurnPredictionSerializer
    permission_classes = [AllowAny]  # Temporarily allow any access for testing
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['risk_segment', 'is_contacted', 'model_version']
    search_fields = ['customer_id', 'customer_name']
    ordering_fields = ['churn_probability', 'prediction_date', 'current_revenue']
    ordering = ['-prediction_date', '-churn_probability']
    
    def get_queryset(self):
        """Filter queryset based on request parameters"""
        queryset = super().get_queryset()
        
        # Filter by risk level
        risk_level = self.request.query_params.get('risk_level')
        if risk_level:
            queryset = queryset.filter(risk_segment=risk_level)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(prediction_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(prediction_date__lte=end_date)
        
        # Filter high risk only
        high_risk_only = self.request.query_params.get('high_risk_only')
        if high_risk_only == 'true':
            queryset = queryset.filter(risk_segment__in=['high', 'critical'])
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        """List churn predictions with summary statistics"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Get summary statistics
        total_customers = queryset.count()
        high_risk_count = queryset.filter(risk_segment__in=['high', 'critical']).count()
        avg_probability = queryset.aggregate(Avg('churn_probability'))['churn_probability__avg'] or 0
        total_revenue_at_risk = queryset.aggregate(Sum('potential_lost_revenue'))['potential_lost_revenue__sum'] or 0
        
        # Paginate results
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = ChurnPredictionListSerializer(page, many=True)
            return self.get_paginated_response({
                'results': serializer.data,
                'summary': {
                    'total_customers': total_customers,
                    'high_risk_count': high_risk_count,
                    'average_probability': round(avg_probability, 3),
                    'total_revenue_at_risk': float(total_revenue_at_risk)
                }
            })
        
        serializer = ChurnPredictionListSerializer(queryset, many=True)
        return Response({
            'results': serializer.data,
            'summary': {
                'total_customers': total_customers,
                'high_risk_count': high_risk_count,
                'average_probability': round(avg_probability, 3),
                'total_revenue_at_risk': float(total_revenue_at_risk)
            }
        })

class CustomerRetentionActionViewSet(ModelViewSet):
    """ViewSet for managing customer retention actions"""
    
    queryset = CustomerRetentionAction.objects.all()
    serializer_class = CustomerRetentionActionSerializer
    permission_classes = [AllowAny]  # Temporarily allow any access for testing
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['action_type', 'result', 'customer_id']
    search_fields = ['customer_id', 'action_description']
    ordering_fields = ['planned_date', 'executed_date', 'cost']
    ordering = ['-created_at']

class ChurnAlertViewSet(ModelViewSet):
    """ViewSet for managing churn alerts"""
    
    queryset = ChurnAlert.objects.all()
    serializer_class = ChurnAlertSerializer
    permission_classes = [AllowAny]  # Temporarily allow any access for testing
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['alert_type', 'severity', 'is_read', 'is_resolved']
    search_fields = ['customer_id', 'title', 'message']
    ordering_fields = ['created_at', 'severity', 'churn_probability']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter queryset based on request parameters"""
        queryset = super().get_queryset()
        
        # Filter unread alerts
        unread_only = self.request.query_params.get('unread_only')
        if unread_only == 'true':
            queryset = queryset.filter(is_read=False)
        
        # Filter unresolved alerts
        unresolved_only = self.request.query_params.get('unresolved_only')
        if unresolved_only == 'true':
            queryset = queryset.filter(is_resolved=False)
        
        return queryset

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_alert_status(request, alert_id):
    """
    Update alert read/resolved status
    """
    try:
        alert = ChurnAlert.objects.get(id=alert_id)
        serializer = AlertUpdateSerializer(data=request.data, partial=True)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        if 'is_read' in data:
            alert.is_read = data['is_read']
            if data['is_read']:
                alert.read_by = request.user
                alert.read_at = timezone.now()
        
        if 'is_resolved' in data:
            alert.is_resolved = data['is_resolved']
            if data['is_resolved']:
                alert.resolved_by = request.user
                alert.resolved_at = timezone.now()
        
        alert.save()
        
        return Response(ChurnAlertSerializer(alert).data)
        
    except ChurnAlert.DoesNotExist:
        return Response({'error': 'Alert not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error updating alert status: {str(e)}")
        return Response(
            {'error': f'Update failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
