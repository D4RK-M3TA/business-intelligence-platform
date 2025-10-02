#!/usr/bin/env python3
"""
Django Views for Enhanced Churn Recommendations
Provides API endpoints for generating and displaying recommendations for medium to high churn customers
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q, Avg, Max, Min
from django.utils import timezone
from datetime import datetime, timedelta
import logging

from .models import ChurnPrediction
from .serializers import ChurnPredictionSerializer
from .enhanced_recommendations import EnhancedChurnRecommendations, RecommendationConfig

logger = logging.getLogger(__name__)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_medium_high_risk_recommendations(request):
    """
    Get recommendations for all medium to high churn risk customers
    """
    try:
        # Get medium to high risk customers
        try:
            risk_customers = ChurnPrediction.objects.filter(
                Q(risk_segment='medium') | Q(risk_segment='high')
            ).order_by('-churn_probability', '-prediction_date')
        except Exception as e:
            logger.error(f"Error filtering risk customers: {str(e)}")
            return Response({
                'error': 'Failed to filter customers by risk level',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        if not risk_customers.exists():
            return Response({
                'message': 'No medium to high risk customers found',
                'recommendations': [],
                'summary': {}
            })
        
        # Initialize enhanced recommendation engine
        config = RecommendationConfig()
        engine = EnhancedChurnRecommendations(config)
        
        all_recommendations = []
        customer_summaries = []
        
        for customer in risk_customers:
            try:
                # Create customer data dictionary for recommendations
                customer_data = {
                'days_since_last_purchase': getattr(customer, 'days_since_last_purchase', 0),
                'pct_change_volume_30d_vs_90d': getattr(customer, 'volume_change_30d_vs_90d', 0),
                'customer_tenure_days': getattr(customer, 'customer_tenure_days', 0),
                'avg_payment_delay_days': getattr(customer, 'avg_payment_delay_days', 0),
                'avg_margin_per_kg_30d': getattr(customer, 'avg_margin_per_kg_30d', 0),
                'unique_products_purchased': getattr(customer, 'unique_products_purchased', 1),
                'complaints_last_90d': getattr(customer, 'complaints_last_90d', 0),
                'days_since_last_contact': getattr(customer, 'days_since_last_contact', 0),
                'customer_lifetime_value': float(customer.current_revenue or 0) * 12,  # Estimate CLV
                'revenue_last_30d': float(customer.current_revenue or 0),
                'volume_last_30d': getattr(customer, 'volume_change_30d_vs_90d', 0)
            }
        except Exception as e:
            logger.error(f"Error creating customer data for {customer.customer_id}: {str(e)}")
            continue
            
        # Generate recommendations for this customer
        try:
            recommendations = engine.generate_customer_recommendations(
                customer_data, 
                customer.churn_probability, 
                customer.risk_segment
                )
            except Exception as e:
                logger.error(f"Error generating recommendations for {customer.customer_id}: {str(e)}")
                recommendations = []
            
            # Add customer info to recommendations
            try:
                for rec in recommendations:
                    rec['customer_id'] = customer.customer_id
                    rec['customer_name'] = customer.customer_name
                    rec['churn_probability'] = customer.churn_probability
                    rec['risk_segment'] = customer.risk_segment
                    rec['current_revenue'] = float(customer.current_revenue or 0)
                    rec['potential_lost_revenue'] = float(customer.potential_lost_revenue or 0)
                
                all_recommendations.extend(recommendations)
            except Exception as e:
                logger.error(f"Error processing recommendations for {customer.customer_id}: {str(e)}")
                continue
            
            # Create customer summary
            try:
                customer_summaries.append({
                'customer_id': customer.customer_id,
                'customer_name': customer.customer_name,
                'churn_probability': customer.churn_probability,
                'risk_segment': customer.risk_segment,
                'current_revenue': float(customer.current_revenue or 0),
                'potential_lost_revenue': float(customer.potential_lost_revenue or 0),
                'recommendations_count': len(recommendations),
                'total_estimated_cost': sum(rec['estimated_cost_zar'] for rec in recommendations),
                'total_expected_revenue': sum(rec['expected_recovered_revenue_zar'] for rec in recommendations)
            })
        except Exception as e:
            logger.error(f"Error creating customer summary for {customer.customer_id}: {str(e)}")
            continue
        
        # Generate overall summary
        try:
            overall_summary = engine.generate_summary_report(all_recommendations)
            
            # Add customer-level insights
            overall_summary['customer_summaries'] = customer_summaries
            overall_summary['total_customers_at_risk'] = len(customer_summaries)
            overall_summary['total_revenue_at_risk'] = sum(cs.get('potential_lost_revenue', 0) for cs in customer_summaries)
        except Exception as e:
            logger.error(f"Error generating overall summary: {str(e)}")
            overall_summary = {
                'total_recommendations': 0,
                'total_estimated_cost_zar': 0,
                'total_expected_revenue_zar': 0,
                'total_roi_multiplier': 0,
                'priority_distribution': {},
                'customer_summaries': customer_summaries,
                'total_customers_at_risk': len(customer_summaries),
                'total_revenue_at_risk': 0
            }
        
        return Response({
            'message': f'Generated {len(all_recommendations)} recommendations for {len(customer_summaries)} customers',
            'recommendations': all_recommendations,
            'summary': overall_summary
        })
        
    except Exception as e:
        logger.error(f"Error generating recommendations: {str(e)}")
        return Response({
            'error': 'Failed to generate recommendations',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_customer_specific_recommendations(request, customer_id):
    """
    Get detailed recommendations for a specific customer
    """
    try:
        # Get customer's latest prediction
        customer_prediction = ChurnPrediction.objects.filter(
            customer_id=customer_id
        ).order_by('-prediction_date').first()
        
        if not customer_prediction:
            return Response({
                'error': 'Customer not found or no predictions available'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Only provide recommendations for medium to high risk customers
        if customer_prediction.risk_segment not in ['medium', 'high']:
            return Response({
                'message': f'Customer {customer_id} is low risk. No recommendations needed.',
                'customer_info': {
                    'customer_id': customer_prediction.customer_id,
                    'customer_name': customer_prediction.customer_name,
                    'churn_probability': customer_prediction.churn_probability,
                    'risk_segment': customer_prediction.risk_segment
                }
            })
        
        # Create customer data dictionary
        customer_data = {
            'days_since_last_purchase': getattr(customer_prediction, 'days_since_last_purchase', 0),
            'pct_change_volume_30d_vs_90d': getattr(customer_prediction, 'volume_change_30d_vs_90d', 0),
            'customer_tenure_days': getattr(customer_prediction, 'customer_tenure_days', 0),
            'avg_payment_delay_days': getattr(customer_prediction, 'avg_payment_delay_days', 0),
            'avg_margin_per_kg_30d': getattr(customer_prediction, 'avg_margin_per_kg_30d', 0),
            'unique_products_purchased': getattr(customer_prediction, 'unique_products_purchased', 1),
            'complaints_last_90d': getattr(customer_prediction, 'complaints_last_90d', 0),
            'days_since_last_contact': getattr(customer_prediction, 'days_since_last_contact', 0),
            'customer_lifetime_value': float(customer_prediction.current_revenue or 0) * 12,
            'revenue_last_30d': float(customer_prediction.current_revenue or 0),
            'volume_last_30d': getattr(customer_prediction, 'volume_last_30d', 0)
        }
        
        # Generate recommendations
        config = RecommendationConfig()
        engine = EnhancedChurnRecommendations(config)
        
        recommendations = engine.generate_customer_recommendations(
            customer_data,
            customer_prediction.churn_probability,
            customer_prediction.risk_segment
        )
        
        # Generate summary report
        summary = engine.generate_summary_report(recommendations)
        
        # Add customer context
        summary['customer_context'] = {
            'customer_id': customer_prediction.customer_id,
            'customer_name': customer_prediction.customer_name,
            'churn_probability': customer_prediction.churn_probability,
            'risk_segment': customer_prediction.risk_segment,
            'current_revenue': float(customer_prediction.current_revenue or 0),
            'potential_lost_revenue': float(customer_prediction.potential_lost_revenue or 0),
            'prediction_date': customer_prediction.prediction_date,
            'model_version': customer_prediction.model_version
        }
        
        return Response({
            'message': f'Generated {len(recommendations)} recommendations for {customer_prediction.customer_name}',
            'recommendations': recommendations,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error generating customer recommendations: {str(e)}")
        return Response({
            'error': 'Failed to generate customer recommendations',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_recommendation_insights(request):
    """
    Get insights and analytics about recommendations across all medium to high risk customers
    """
    try:
        # Get all medium to high risk customers
        risk_customers = ChurnPrediction.objects.filter(
            Q(risk_segment='medium') | Q(risk_segment='high')
        )
        
        if not risk_customers.exists():
            return Response({
                'message': 'No medium to high risk customers found',
                'insights': {}
            })
        
        # Calculate insights
        total_customers = risk_customers.count()
        high_risk_count = risk_customers.filter(risk_segment='high').count()
        medium_risk_count = risk_customers.filter(risk_segment='medium').count()
        
        total_revenue_at_risk = sum(float(c.current_revenue or 0) for c in risk_customers)
        avg_churn_probability = risk_customers.aggregate(
            avg_prob=Avg('churn_probability')
        )['avg_prob'] or 0
        
        # Risk distribution by revenue
        revenue_risk_distribution = {
            'high_risk_revenue': sum(float(c.current_revenue or 0) for c in risk_customers if c.risk_segment == 'high'),
            'medium_risk_revenue': sum(float(c.current_revenue or 0) for c in risk_customers if c.risk_segment == 'medium')
        }
        
        # Time-based insights
        recent_predictions = risk_customers.filter(
            prediction_date__gte=timezone.now() - timedelta(days=30)
        )
        recent_count = recent_predictions.count()
        
        insights = {
            'total_customers_at_risk': total_customers,
            'risk_distribution': {
                'high_risk': high_risk_count,
                'medium_risk': medium_risk_count
            },
            'revenue_insights': {
                'total_revenue_at_risk': total_revenue_at_risk,
                'revenue_risk_distribution': revenue_risk_distribution,
                'avg_revenue_per_customer': total_revenue_at_risk / total_customers if total_customers > 0 else 0
            },
            'churn_insights': {
                'average_churn_probability': avg_churn_probability,
                'highest_churn_probability': risk_customers.aggregate(max_prob=Max('churn_probability'))['max_prob'] or 0,
                'lowest_churn_probability': risk_customers.aggregate(min_prob=Min('churn_probability'))['min_prob'] or 0
            },
            'temporal_insights': {
                'recent_predictions_30d': recent_count,
                'prediction_frequency': 'daily' if recent_count > 0 else 'none'
            },
            'business_impact': {
                'total_potential_lost_revenue': sum(float(c.potential_lost_revenue or 0) for c in risk_customers),
                'estimated_retention_cost': total_revenue_at_risk * 0.12,  # 12% of revenue
                'potential_roi_from_retention': (total_revenue_at_risk * 0.8) - (total_revenue_at_risk * 0.12)
            }
        }
        
        return Response({
            'message': 'Recommendation insights generated successfully',
            'insights': insights
        })
        
    except Exception as e:
        logger.error(f"Error generating insights: {str(e)}")
        return Response({
            'error': 'Failed to generate insights',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
