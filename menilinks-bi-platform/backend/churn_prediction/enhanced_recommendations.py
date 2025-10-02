#!/usr/bin/env python3
"""
Enhanced Churn Recommendations Service for Menilinks BI Platform
Provides actionable recommendations for medium to high churn risk customers
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

@dataclass
class RecommendationConfig:
    """Configuration for recommendation generation"""
    # Priority thresholds
    high_priority_threshold: float = 0.8
    medium_priority_threshold: float = 0.6
    
    # Business impact thresholds
    revenue_at_risk_threshold: float = 100000  # ZAR
    volume_decline_threshold: float = -30.0    # Percentage
    
    # Retention cost estimates
    high_risk_retention_cost_pct: float = 0.15  # 15% of revenue
    medium_risk_retention_cost_pct: float = 0.10  # 10% of revenue
    
    # Response time thresholds
    immediate_response_hours: int = 24
    urgent_response_hours: int = 72
    standard_response_hours: int = 168  # 1 week

class EnhancedChurnRecommendations:
    """Enhanced recommendation engine for churn prevention"""
    
    def __init__(self, config: RecommendationConfig = None):
        self.config = config or RecommendationConfig()
        
    def generate_customer_recommendations(self, 
                                        customer_data: Dict[str, Any],
                                        churn_probability: float,
                                        risk_segment: str) -> List[Dict[str, Any]]:
        """Generate comprehensive recommendations for a customer"""
        
        recommendations = []
        
        # Only generate recommendations for medium to high risk customers
        if risk_segment.lower() not in ['medium', 'high']:
            return []
        
        # 1. Immediate Action Recommendations
        immediate_recs = self._generate_immediate_actions(customer_data, churn_probability)
        recommendations.extend(immediate_recs)
        
        # 2. Retention Strategy Recommendations
        retention_recs = self._generate_retention_strategies(customer_data, churn_probability)
        recommendations.extend(retention_recs)
        
        # 3. Revenue Recovery Recommendations
        revenue_recs = self._generate_revenue_recovery(customer_data, churn_probability)
        recommendations.extend(revenue_recs)
        
        # 4. Customer Experience Recommendations
        experience_recs = self._generate_experience_improvements(customer_data, churn_probability)
        recommendations.extend(experience_recs)
        
        # 5. Competitive Analysis Recommendations
        competitive_recs = self._generate_competitive_insights(customer_data, churn_probability)
        recommendations.extend(competitive_recs)
        
        # Sort by priority and expected ROI
        recommendations = self._prioritize_recommendations(recommendations, churn_probability)
        
        return recommendations[:5]  # Return top 5 recommendations
    
    def _generate_immediate_actions(self, customer_data: Dict[str, Any], 
                                   churn_probability: float) -> List[Dict[str, Any]]:
        """Generate immediate action recommendations"""
        recommendations = []
        
        # Days since last purchase
        days_since_purchase = customer_data.get('days_since_last_purchase', 0)
        if days_since_purchase > 30:
            recommendations.append({
                'category': 'Immediate Action',
                'action': f'URGENT: Customer inactive for {days_since_purchase} days',
                'description': f'Contact customer within {self.config.immediate_response_hours} hours. '
                             f'Offer immediate assistance and urgent order processing.',
                'priority': 'Critical',
                'response_time_hours': self.config.immediate_response_hours,
                'estimated_cost_zar': 50000,
                'expected_recovered_revenue_zar': 200000,
                'roi_multiplier': 4.0,
                'success_probability': 0.7,
                'execution_steps': [
                    'Call customer immediately',
                    'Schedule emergency meeting',
                    'Prepare urgent order proposal',
                    'Offer expedited delivery'
                ]
            })
        
        # Volume decline
        volume_change = customer_data.get('pct_change_volume_30d_vs_90d', 0)
        if volume_change < self.config.volume_decline_threshold:
            recommendations.append({
                'category': 'Immediate Action',
                'action': f'Volume declined by {abs(volume_change):.1f}%',
                'description': 'Schedule urgent account review meeting to understand volume decline reasons.',
                'priority': 'High',
                'response_time_hours': self.config.urgent_response_hours,
                'estimated_cost_zar': 25000,
                'expected_recovered_revenue_zar': 150000,
                'roi_multiplier': 6.0,
                'success_probability': 0.6,
                'execution_steps': [
                    'Schedule account review within 72 hours',
                    'Prepare volume analysis report',
                    'Offer volume-based pricing incentives',
                    'Identify alternative product solutions'
                ]
            })
        
        return recommendations
    
    def _generate_retention_strategies(self, customer_data: Dict[str, Any], 
                                     churn_probability: float) -> List[Dict[str, Any]]:
        """Generate customer retention strategies"""
        recommendations = []
        
        # Customer tenure analysis
        tenure_days = customer_data.get('customer_tenure_days', 0)
        if tenure_days < 180:  # Less than 6 months
            recommendations.append({
                'category': 'Retention Strategy',
                'action': 'New customer retention program',
                'description': 'Implement comprehensive onboarding and retention program for new customer.',
                'priority': 'High',
                'response_time_hours': self.config.standard_response_hours,
                'estimated_cost_zar': 75000,
                'expected_recovered_revenue_zar': 300000,
                'roi_multiplier': 4.0,
                'success_probability': 0.8,
                'execution_steps': [
                    'Assign dedicated account manager',
                    'Create personalized onboarding plan',
                    'Schedule regular check-ins (weekly for first month)',
                    'Provide training and support resources',
                    'Offer loyalty program enrollment'
                ]
            })
        
        # Payment behavior
        payment_delay = customer_data.get('avg_payment_delay_days', 0)
        if payment_delay > 45:
            recommendations.append({
                'category': 'Retention Strategy',
                'action': 'Payment terms optimization',
                'description': f'Customer has {payment_delay} days average payment delay. '
                             f'Review and optimize payment terms.',
                'priority': 'Medium',
                'response_time_hours': self.config.standard_response_hours,
                'estimated_cost_zar': 15000,
                'expected_recovered_revenue_zar': 80000,
                'roi_multiplier': 5.3,
                'success_probability': 0.7,
                'execution_steps': [
                    'Review current payment terms',
                    'Offer flexible payment options',
                    'Implement payment reminders',
                    'Consider early payment discounts'
                ]
            })
        
        return recommendations
    
    def _generate_revenue_recovery(self, customer_data: Dict[str, Any], 
                                 churn_probability: float) -> List[Dict[str, Any]]:
        """Generate revenue recovery recommendations"""
        recommendations = []
        
        # Margin optimization
        avg_margin = customer_data.get('avg_margin_per_kg_30d', 0)
        if avg_margin < 600:  # Low margin threshold
            recommendations.append({
                'category': 'Revenue Recovery',
                'action': 'Margin optimization strategy',
                'description': f'Current margin: R{avg_margin:.2f}/kg. Implement margin improvement strategy.',
                'priority': 'Medium',
                'response_time_hours': self.config.standard_response_hours,
                'estimated_cost_zar': 30000,
                'expected_recovered_revenue_zar': 120000,
                'roi_multiplier': 4.0,
                'success_probability': 0.6,
                'execution_steps': [
                    'Analyze current pricing structure',
                    'Identify value-added services',
                    'Review volume-based pricing',
                    'Consider premium product options',
                    'Negotiate long-term contracts'
                ]
            })
        
        # Cross-selling opportunities
        product_diversity = customer_data.get('unique_products_purchased', 1)
        if product_diversity < 3:
            recommendations.append({
                'category': 'Revenue Recovery',
                'action': 'Product portfolio expansion',
                'description': f'Customer only purchases {product_diversity} product type(s). '
                             f'Identify cross-selling opportunities.',
                'priority': 'Medium',
                'response_time_hours': self.config.standard_response_hours,
                'estimated_cost_zar': 20000,
                'expected_recovered_revenue_zar': 100000,
                'roi_multiplier': 5.0,
                'success_probability': 0.5,
                'execution_steps': [
                    'Analyze customer needs and requirements',
                    'Identify complementary products',
                    'Prepare cross-selling proposal',
                    'Offer bundled pricing',
                    'Provide product demonstrations'
                ]
            })
        
        return recommendations
    
    def _generate_experience_improvements(self, customer_data: Dict[str, Any], 
                                       churn_probability: float) -> List[Dict[str, Any]]:
        """Generate customer experience improvement recommendations"""
        recommendations = []
        
        # Service quality
        complaints_count = customer_data.get('complaints_last_90d', 0)
        if complaints_count > 1:
            recommendations.append({
                'category': 'Experience Improvement',
                'action': 'Service quality enhancement',
                'description': f'Customer has {complaints_count} complaints in last 90 days. '
                             f'Implement service improvement plan.',
                'priority': 'High',
                'response_time_hours': self.config.urgent_response_hours,
                'estimated_cost_zar': 40000,
                'expected_recovered_revenue_zar': 180000,
                'roi_multiplier': 4.5,
                'success_probability': 0.7,
                'execution_steps': [
                    'Review and address all complaints',
                    'Implement corrective actions',
                    'Assign senior account manager',
                    'Schedule regular service reviews',
                    'Provide compensation if appropriate'
                ]
            })
        
        # Communication frequency
        last_contact_days = customer_data.get('days_since_last_contact', 0)
        if last_contact_days > 14:
            recommendations.append({
                'category': 'Experience Improvement',
                'action': 'Communication frequency increase',
                'description': f'No contact for {last_contact_days} days. Increase communication frequency.',
                'priority': 'Medium',
                'response_time_hours': self.config.standard_response_hours,
                'estimated_cost_zar': 10000,
                'expected_recovered_revenue_zar': 60000,
                'roi_multiplier': 6.0,
                'success_probability': 0.8,
                'execution_steps': [
                    'Schedule weekly check-in calls',
                    'Send monthly newsletters',
                    'Provide regular market updates',
                    'Invite to industry events',
                    'Share relevant case studies'
                ]
            })
        
        return recommendations
    
    def _generate_competitive_insights(self, customer_data: Dict[str, Any], 
                                     churn_probability: float) -> List[Dict[str, Any]]:
        """Generate competitive analysis recommendations"""
        recommendations = []
        
        # Market positioning
        if churn_probability > 0.8:  # Very high churn risk
            recommendations.append({
                'category': 'Competitive Analysis',
                'action': 'Competitive threat assessment',
                'description': 'High churn risk suggests competitive pressure. Conduct competitive analysis.',
                'priority': 'High',
                'response_time_hours': self.config.urgent_response_hours,
                'estimated_cost_zar': 50000,
                'expected_recovered_revenue_zar': 250000,
                'roi_multiplier': 5.0,
                'success_probability': 0.6,
                'execution_steps': [
                    'Conduct competitive pricing analysis',
                    'Review competitor offerings',
                    'Identify unique value propositions',
                    'Develop competitive response strategy',
                    'Implement loyalty programs'
                ]
            })
        
        # Value proposition
        customer_value = customer_data.get('customer_lifetime_value', 0)
        if customer_value > 1000000:  # High-value customer
            recommendations.append({
                'category': 'Competitive Analysis',
                'action': 'Premium service offering',
                'description': f'High-value customer (R{customer_value:,.0f}). Offer premium services.',
                'priority': 'High',
                'response_time_hours': self.config.standard_response_hours,
                'estimated_cost_zar': 60000,
                'expected_recovered_revenue_zar': 300000,
                'roi_multiplier': 5.0,
                'success_probability': 0.7,
                'execution_steps': [
                    'Assign VIP account manager',
                    'Offer priority processing',
                    'Provide dedicated support line',
                    'Create custom solutions',
                    'Offer exclusive pricing'
                ]
            })
        
        return recommendations
    
    def _prioritize_recommendations(self, recommendations: List[Dict[str, Any]], 
                                  churn_probability: float) -> List[Dict[str, Any]]:
        """Prioritize recommendations based on priority, ROI, and success probability"""
        
        for rec in recommendations:
            # Calculate composite score
            priority_score = {'Critical': 4, 'High': 3, 'Medium': 2, 'Low': 1}[rec['priority']]
            roi_score = min(rec['roi_multiplier'] / 2, 5)  # Normalize ROI to 0-5 scale
            success_score = rec['success_probability'] * 5  # Convert to 0-5 scale
            
            # Weighted composite score
            rec['composite_score'] = (
                priority_score * 0.4 + 
                roi_score * 0.35 + 
                success_score * 0.25
            )
        
        # Sort by composite score (descending)
        recommendations.sort(key=lambda x: x['composite_score'], reverse=True)
        
        return recommendations
    
    def generate_summary_report(self, recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a summary report of all recommendations"""
        if not recommendations:
            return {'message': 'No recommendations generated'}
        
        total_cost = sum(rec['estimated_cost_zar'] for rec in recommendations)
        total_expected_revenue = sum(rec['expected_recovered_revenue_zar'] for rec in recommendations)
        total_roi = (total_expected_revenue - total_cost) / total_cost if total_cost > 0 else 0
        
        priority_distribution = {}
        category_distribution = {}
        
        for rec in recommendations:
            priority = rec['priority']
            category = rec['category']
            
            priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
            category_distribution[category] = category_distribution.get(category, 0) + 1
        
        return {
            'total_recommendations': len(recommendations),
            'total_estimated_cost_zar': total_cost,
            'total_expected_revenue_zar': total_expected_revenue,
            'total_roi_multiplier': total_roi,
            'priority_distribution': priority_distribution,
            'category_distribution': category_distribution,
            'recommendations': recommendations
        }

# Example usage and testing
if __name__ == "__main__":
    # Test the recommendation engine
    config = RecommendationConfig()
    engine = EnhancedChurnRecommendations(config)
    
    # Sample customer data
    sample_customer = {
        'days_since_last_purchase': 45,
        'pct_change_volume_30d_vs_90d': -35.0,
        'customer_tenure_days': 120,
        'avg_payment_delay_days': 60,
        'avg_margin_per_kg_30d': 450.0,
        'unique_products_purchased': 2,
        'complaints_last_90d': 2,
        'days_since_last_contact': 21,
        'customer_lifetime_value': 1500000
    }
    
    # Generate recommendations
    recommendations = engine.generate_customer_recommendations(
        sample_customer, 
        churn_probability=0.75, 
        risk_segment='high'
    )
    
    # Generate summary report
    summary = engine.generate_summary_report(recommendations)
    
    print("Enhanced Churn Recommendations Test")
    print("=" * 50)
    print(f"Generated {summary['total_recommendations']} recommendations")
    print(f"Total estimated cost: R{summary['total_estimated_cost_zar']:,.0f}")
    print(f"Total expected revenue: R{summary['total_expected_revenue_zar']:,.0f}")
    print(f"Total ROI multiplier: {summary['total_roi_multiplier']:.1f}x")
    print("\nPriority Distribution:")
    for priority, count in summary['priority_distribution'].items():
        print(f"  {priority}: {count}")
    print("\nCategory Distribution:")
    for category, count in summary['category_distribution'].items():
        print(f"  {category}: {count}")
