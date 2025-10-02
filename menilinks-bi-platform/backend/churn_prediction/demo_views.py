#!/usr/bin/env python3
"""
Demo Views: Safe API endpoints for presentation purposes
These endpoints simulate high-risk customer scenarios without affecting production data.
"""

import logging
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from datetime import datetime
from .models import ChurnPrediction

logger = logging.getLogger(__name__)

@api_view(['POST'])
@permission_classes([AllowAny])  # Allow public access for demo purposes
def create_demo_high_risk_customer(request):
    """
    Create a demo high-risk customer for presentation purposes
    """
    try:
        # Demo customer data (safe, presentation-only)
        demo_customer_id = "DEMO_HIGH_RISK_CUSTOMER"
        
        # Check if demo customer already exists
        existing_demo = ChurnPrediction.objects.filter(customer_id=demo_customer_id).first()
        if existing_demo:
            return Response({
                'message': 'Demo customer already exists',
                'customer_id': demo_customer_id,
                'churn_probability': existing_demo.churn_probability,
                'risk_segment': existing_demo.risk_segment,
                'status': 'existing'
            })
        
        # Create demo customer with artificially high churn risk
        demo_prediction = ChurnPrediction.objects.create(
            customer_id=demo_customer_id,
            customer_name="DEMO High Risk Customer",
            churn_probability=0.85,  # 85% churn probability (high risk)
            risk_segment="high",
            predicted_volume_change_pct=-65.0,  # Significant volume decline
            confidence_score=0.90,
            top_drivers=[],  # Will be populated by prediction
            recommendations=[],  # Will be populated by prediction
            model_version="demo_high_risk",
            prediction_date=timezone.now(),
            as_of_date="2024-05-31",
            current_revenue=500000.0,  # R500K revenue
            potential_lost_revenue=425000.0,  # 85% of revenue at risk
            retention_cost_estimate=42500.0,  # 10% of revenue at risk
            roi_estimate=9.0,  # 9x ROI
            is_contacted=False,
            contact_date=None,
            contacted_by=None,
            contact_notes="Demo customer for presentation purposes",
            retention_action_taken="",
            action_date=None,
            action_result=""
        )
        
        logger.info(f"Created demo high-risk customer: {demo_customer_id}")
        
        return Response({
            'message': 'Demo high-risk customer created successfully',
            'customer_id': demo_customer_id,
            'churn_probability': demo_prediction.churn_probability,
            'risk_segment': demo_prediction.risk_segment,
            'volume_change': demo_prediction.predicted_volume_change_pct,
            'revenue_at_risk': demo_prediction.potential_lost_revenue,
            'status': 'created'
        })
        
    except Exception as e:
        logger.error(f"Error creating demo customer: {str(e)}")
        return Response({
            'error': 'Failed to create demo customer',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['DELETE'])
@permission_classes([AllowAny])  # Allow public access for demo purposes
def cleanup_demo_customer(request):
    """
    Clean up demo customer after presentation
    """
    try:
        demo_customer = ChurnPrediction.objects.filter(
            customer_id__contains="DEMO_HIGH_RISK"
        ).first()
        
        if demo_customer:
            customer_id = demo_customer.customer_id
            demo_customer.delete()
            logger.info(f"Cleaned up demo customer: {customer_id}")
            
            return Response({
                'message': 'Demo customer cleaned up successfully',
                'customer_id': customer_id,
                'status': 'cleaned'
            })
        else:
            return Response({
                'message': 'No demo customer found to clean up',
                'status': 'none_found'
            })
            
    except Exception as e:
        logger.error(f"Error cleaning up demo customer: {str(e)}")
        return Response({
            'error': 'Failed to clean up demo customer',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])  # Allow public access for demo purposes
def get_demo_status(request):
    """
    Get current demo status
    """
    try:
        demo_customers = ChurnPrediction.objects.filter(
            customer_id__contains="DEMO_HIGH_RISK"
        )
        
        demo_data = []
        for customer in demo_customers:
            demo_data.append({
                'customer_id': customer.customer_id,
                'customer_name': customer.customer_name,
                'churn_probability': customer.churn_probability,
                'risk_segment': customer.risk_segment,
                'volume_change': customer.predicted_volume_change_pct,
                'revenue_at_risk': customer.potential_lost_revenue,
                'created_at': customer.created_at.isoformat() if customer.created_at else None
            })
        
        return Response({
            'demo_mode_active': len(demo_customers) > 0,
            'demo_customers_count': len(demo_customers),
            'demo_customers': demo_data,
            'status': 'active' if demo_customers else 'inactive'
        })
        
    except Exception as e:
        logger.error(f"Error getting demo status: {str(e)}")
        return Response({
            'error': 'Failed to get demo status',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
