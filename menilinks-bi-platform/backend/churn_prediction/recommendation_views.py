#!/usr/bin/env python3
"""
Enhanced Churn Recommendation Views
Provides API endpoints for AI-powered customer retention recommendations
"""
import logging
from django.db.models import Q, Avg, Max, Min, Sum
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from .models import ChurnPrediction
from .serializers import ChurnPredictionSerializer
from .enhanced_recommendations import EnhancedChurnRecommendations, RecommendationConfig

logger = logging.getLogger(__name__)

@api_view(['GET'])
@permission_classes([AllowAny])  # Allow public access for development
def get_medium_high_risk_recommendations(request):
    """
    Get AI-powered recommendations for all customers (low, medium, and high risk)
    """
    try:
        # Initialize recommendation engine
        config = RecommendationConfig()
        engine = EnhancedChurnRecommendations(config)
        
        # Get all customers with predictions (including low risk)
        try:
            risk_customers = ChurnPrediction.objects.filter(
                Q(risk_segment='medium') | Q(risk_segment='high') | Q(risk_segment='low')
            ).order_by('-churn_probability', '-prediction_date')
        except Exception as e:
            logger.error(f"Error filtering risk customers: {str(e)}")
            return Response({
                'error': 'Failed to filter customers by risk level',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        if not risk_customers.exists():
            return Response({
                'recommendations': [],
                'summary': {
                    'total_recommendations': 0,
                    'total_estimated_cost_zar': 0,
                    'total_expected_revenue_zar': 0,
                    'total_roi_multiplier': 0,
                    'priority_distribution': {},
                    'customer_summaries': []
                }
            })
        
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
            
            # Use stored recommendations from the prediction, or generate new ones if none exist
            try:
                if hasattr(customer, 'recommendations') and customer.recommendations:
                    recommendations = customer.recommendations
                else:
                    # Fallback to generating new recommendations
                    recommendations = engine.generate_customer_recommendations(
                        customer_data, 
                        customer.churn_probability, 
                        customer.risk_segment
                    )
            except Exception as e:
                logger.error(f"Error getting recommendations for {customer.customer_id}: {str(e)}")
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
                    'total_estimated_cost': sum(rec.get('estimated_cost_zar', 0) for rec in recommendations),
                    'total_expected_revenue': sum(rec.get('expected_recovered_revenue_zar', 0) for rec in recommendations)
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
            'recommendations': all_recommendations,
            'summary': overall_summary
        })
        
    except Exception as e:
        logger.error(f"Error in get_medium_high_risk_recommendations: {str(e)}")
        return Response({
            'error': 'Failed to generate recommendations',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])  # Allow public access for development
def get_customer_specific_recommendations(request, customer_id):
    """
    Get recommendations for a specific customer
    """
    try:
        # Get customer prediction
        try:
            customer = ChurnPrediction.objects.get(customer_id=customer_id)
        except ChurnPrediction.DoesNotExist:
            return Response({
                'error': 'Customer not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Initialize recommendation engine
        config = RecommendationConfig()
        engine = EnhancedChurnRecommendations(config)
        
        # Create customer data dictionary
        customer_data = {
            'days_since_last_purchase': getattr(customer, 'days_since_last_purchase', 0),
            'pct_change_volume_30d_vs_90d': getattr(customer, 'volume_change_30d_vs_90d', 0),
            'customer_tenure_days': getattr(customer, 'customer_tenure_days', 0),
            'avg_payment_delay_days': getattr(customer, 'avg_payment_delay_days', 0),
            'avg_margin_per_kg_30d': getattr(customer, 'avg_margin_per_kg_30d', 0),
            'unique_products_purchased': getattr(customer, 'unique_products_purchased', 1),
            'complaints_last_90d': getattr(customer, 'complaints_last_90d', 0),
            'days_since_last_contact': getattr(customer, 'days_since_last_contact', 0),
            'customer_lifetime_value': float(customer.current_revenue or 0) * 12,
            'revenue_last_30d': float(customer.current_revenue or 0),
            'volume_last_30d': getattr(customer, 'volume_change_30d_vs_90d', 0)
        }
        
        # Generate recommendations
        recommendations = engine.generate_customer_recommendations(
            customer_data,
            customer.churn_probability,
            customer.risk_segment
        )
        
        # Add customer context
        for rec in recommendations:
            rec.update({
                'customer_id': customer.customer_id,
                'customer_name': customer.customer_name,
                'churn_probability': customer.churn_probability,
                'risk_segment': customer.risk_segment,
                'current_revenue': float(customer.current_revenue or 0),
                'potential_lost_revenue': float(customer.potential_lost_revenue or 0)
            })
        
        return Response({
            'customer': {
                'customer_id': customer.customer_id,
                'customer_name': customer.customer_name,
                'risk_segment': customer.risk_segment,
                'churn_probability': customer.churn_probability,
                'current_revenue': float(customer.current_revenue or 0),
                'potential_lost_revenue': float(customer.potential_lost_revenue or 0)
            },
            'recommendations': recommendations
        })
        
    except Exception as e:
        logger.error(f"Error in get_customer_specific_recommendations: {str(e)}")
        return Response({
            'error': 'Failed to generate customer recommendations',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])  # Allow public access for development
def get_recommendation_insights(request):
    """
    Get analytics and insights about recommendations
    """
    try:
        # Get all recommendations data
        risk_customers = ChurnPrediction.objects.filter(
            Q(risk_segment='medium') | Q(risk_segment='high')
        )
        
        # Calculate insights
        total_customers_at_risk = risk_customers.count()
        avg_churn_probability = risk_customers.aggregate(Avg('churn_probability'))['churn_probability__avg'] or 0
        total_revenue_at_risk = risk_customers.aggregate(Sum('potential_lost_revenue'))['potential_lost_revenue__sum'] or 0
        
        # Risk distribution
        risk_distribution = {
            'medium': risk_customers.filter(risk_segment='medium').count(),
            'high': risk_customers.filter(risk_segment='high').count()
        }
        
        # Top risk factors (simplified)
        top_risk_factors = [
            'Volume decline',
            'Payment delays',
            'Low margin',
            'Customer complaints',
            'Inactivity period'
        ]
        
        insights = {
            'total_customers_at_risk': total_customers_at_risk,
            'average_churn_probability': round(avg_churn_probability, 3),
            'total_revenue_at_risk': float(total_revenue_at_risk),
            'risk_distribution': risk_distribution,
            'top_risk_factors': top_risk_factors,
            'recommendation_categories': [
                'Immediate Actions',
                'Retention Strategies',
                'Revenue Recovery',
                'Experience Improvements',
                'Competitive Analysis'
            ]
        }
        
        return Response(insights)
        
    except Exception as e:
        logger.error(f"Error in get_recommendation_insights: {str(e)}")
        return Response({
            'error': 'Failed to generate insights',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
