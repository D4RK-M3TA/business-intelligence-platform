"""
Django REST API Views for Customer Churn Prediction
Provides endpoints for churn prediction and model management
"""

import json
import logging
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
import joblib
import numpy as np

from churn_service import ChurnModel, ChurnConfig, predict_customers

logger = logging.getLogger(__name__)

# Global model instance (in production, use proper model management)
_model_instance = None
_model_config = None

def get_model_instance():
    """Get or load the churn prediction model"""
    global _model_instance, _model_config
    
    if _model_instance is None:
        try:
            config = ChurnConfig()
            _model_instance = ChurnModel(config)
            _model_instance.load_model('churn_model.joblib', 'scaler.joblib', 'churn_features.json')
            _model_config = config
            logger.info("Model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            raise
    
    return _model_instance, _model_config

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def predict_churn(request):
    """
    Predict churn for specific customers
    
    Request body:
    {
        "customer_ids": ["Customer1", "Customer2"],
        "as_of_date": "2024-12-01"  // Optional, defaults to today
    }
    
    Response:
    [
        {
            "customer_id": "Customer1",
            "churn_probability": 0.82,
            "risk_segment": "High",
            "predicted_volume_change_pct": -45.3,
            "top_drivers": [
                {"feature": "days_since_last_purchase", "contribution": 0.35},
                {"feature": "pct_change_quantity_30d_vs_90d", "contribution": 0.30}
            ],
            "recommendations": [
                {
                    "action": "Contact account manager and offer 10% one-time discount",
                    "estimated_cost_zar": 25000,
                    "expected_recovered_revenue_zar": 150000
                }
            ],
            "model_version": "churn_rf_v1.0",
            "confidence": 0.87,
            "timestamp": "2024-12-01T10:00:00Z"
        }
    ]
    """
    try:
        data = request.data
        
        # Validate input
        if 'customer_ids' not in data:
            return Response(
                {'error': 'customer_ids is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        customer_ids = data['customer_ids']
        as_of_date = data.get('as_of_date', datetime.now().strftime('%Y-%m-%d'))
        
        if not isinstance(customer_ids, list) or len(customer_ids) == 0:
            return Response(
                {'error': 'customer_ids must be a non-empty list'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get model instance
        model_instance, config = get_model_instance()
        
        # Make predictions
        predictions = model_instance.predict_customers(
            'menilinks_combined_profit_expense_data.csv',
            customer_ids,
            as_of_date
        )
        
        # Log prediction request for audit
        logger.info(f"Churn prediction requested for {len(customer_ids)} customers at {as_of_date}")
        
        return Response(predictions, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in predict_churn: {str(e)}")
        return Response(
            {'error': f'Prediction failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def predict_churn_batch(request):
    """
    Predict churn for customers from CSV upload
    
    Request: Multipart form with CSV file
    Response: CSV file with predictions
    """
    try:
        if 'file' not in request.FILES:
            return Response(
                {'error': 'CSV file is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        csv_file = request.FILES['file']
        as_of_date = request.POST.get('as_of_date', datetime.now().strftime('%Y-%m-%d'))
        
        # Validate file type
        if not csv_file.name.endswith('.csv'):
            return Response(
                {'error': 'File must be a CSV'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Read CSV
        df = pd.read_csv(csv_file)
        
        if 'customer_id' not in df.columns:
            return Response(
                {'error': 'CSV must contain customer_id column'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        customer_ids = df['customer_id'].tolist()
        
        # Get model instance
        model_instance, config = get_model_instance()
        
        # Make predictions
        predictions = model_instance.predict_customers(
            'menilinks_combined_profit_expense_data.csv',
            customer_ids,
            as_of_date
        )
        
        # Create response DataFrame
        results_df = pd.DataFrame(predictions)
        
        # Flatten recommendations and drivers
        results_df['recommendations_json'] = results_df['recommendations'].apply(json.dumps)
        results_df['top_drivers_json'] = results_df['top_drivers'].apply(json.dumps)
        
        # Select columns for CSV output
        csv_columns = [
            'customer_id', 'churn_probability', 'risk_segment', 
            'predicted_volume_change_pct', 'recommendations_json', 
            'top_drivers_json', 'model_version', 'confidence', 'timestamp'
        ]
        
        output_df = results_df[csv_columns]
        
        # Create CSV response
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="churn_predictions_{as_of_date}.csv"'
        
        output_df.to_csv(response, index=False)
        
        logger.info(f"Batch prediction completed for {len(customer_ids)} customers")
        
        return response
        
    except Exception as e:
        logger.error(f"Error in predict_churn_batch: {str(e)}")
        return Response(
            {'error': f'Batch prediction failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def churn_metrics(request):
    """
    Get model metrics and feature importances
    
    Response:
    {
        "model_version": "churn_rf_v1.0",
        "training_date": "2024-12-01T10:00:00Z",
        "metrics": {
            "auc_score": 0.85,
            "precision": 0.78,
            "recall": 0.82,
            "f1_score": 0.80
        },
        "feature_importance": [
            {"feature": "days_since_last_purchase", "importance": 0.15},
            {"feature": "pct_change_volume_30d_vs_90d", "importance": 0.12}
        ],
        "model_info": {
            "n_samples": 1000,
            "n_features": 25,
            "class_distribution": {"0": 800, "1": 200}
        }
    }
    """
    try:
        # Load training results
        with open('training_results.json', 'r') as f:
            training_results = json.load(f)
        
        # Get model instance for additional info
        model_instance, config = get_model_instance()
        
        response_data = {
            'model_version': training_results.get('model_version', 'unknown'),
            'training_date': training_results.get('training_date', 'unknown'),
            'metrics': {
                'auc_score': training_results.get('auc_score', 0),
                'precision': training_results.get('precision', 0),
                'recall': training_results.get('recall', 0),
                'f1_score': training_results.get('f1_score', 0)
            },
            'feature_importance': training_results.get('feature_importance', [])[:10],
            'model_info': {
                'n_samples': training_results.get('n_samples', 0),
                'n_features': training_results.get('n_features', 0),
                'class_distribution': training_results.get('class_distribution', {})
            },
            'config': {
                'high_risk_threshold': config.high_risk_threshold,
                'medium_risk_threshold': config.medium_risk_threshold,
                'churn_volume_threshold': config.churn_volume_threshold,
                'feature_window_days': config.feature_window_days,
                'prediction_window_days': config.prediction_window_days
            }
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in churn_metrics: {str(e)}")
        return Response(
            {'error': f'Failed to retrieve metrics: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def retrain_model(request):
    """
    Trigger model retraining
    
    Request body:
    {
        "data_path": "path/to/new/data.csv",
        "as_of_date": "2024-12-01",
        "model_version": "churn_rf_v1.1"
    }
    """
    try:
        data = request.data
        
        # Validate input
        required_fields = ['data_path', 'as_of_date']
        for field in required_fields:
            if field not in data:
                return Response(
                    {'error': f'{field} is required'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Import training function
        from train_churn_model import main as train_main
        
        # Set up arguments for training
        import sys
        sys.argv = [
            'train_churn_model.py',
            '--data_path', data['data_path'],
            '--as_of_date', data['as_of_date'],
            '--model_version', data.get('model_version', 'churn_rf_v1.1')
        ]
        
        # Run training (in production, this should be async)
        train_main()
        
        # Reset global model instance to force reload
        global _model_instance
        _model_instance = None
        
        logger.info(f"Model retraining completed for version {data.get('model_version', 'churn_rf_v1.1')}")
        
        return Response(
            {'message': 'Model retraining completed successfully'}, 
            status=status.HTTP_200_OK
        )
        
    except Exception as e:
        logger.error(f"Error in retrain_model: {str(e)}")
        return Response(
            {'error': f'Model retraining failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def health_check(request):
    """
    Health check endpoint for the churn prediction service
    """
    try:
        # Try to load model
        model_instance, config = get_model_instance()
        
        health_status = {
            'status': 'healthy',
            'model_loaded': True,
            'model_version': model_instance.model_version,
            'timestamp': datetime.now().isoformat(),
            'service': 'customer_churn_prediction'
        }
        
        return Response(health_status, status=status.HTTP_200_OK)
        
    except Exception as e:
        health_status = {
            'status': 'unhealthy',
            'model_loaded': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat(),
            'service': 'customer_churn_prediction'
        }
        
        return Response(health_status, status=status.HTTP_503_SERVICE_UNAVAILABLE)

# URL patterns (add to urls.py)
"""
from django.urls import path
from . import django_views

urlpatterns = [
    path('api/predict-churn/', django_views.predict_churn, name='predict_churn'),
    path('api/predict-churn-batch/', django_views.predict_churn_batch, name='predict_churn_batch'),
    path('api/churn-metrics/', django_views.churn_metrics, name='churn_metrics'),
    path('api/retrain-model/', django_views.retrain_model, name='retrain_model'),
    path('api/health/', django_views.health_check, name='health_check'),
]
"""
