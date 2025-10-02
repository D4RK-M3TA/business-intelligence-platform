#!/usr/bin/env python3
"""
Demo Script: Simulate High-Risk Churn Customer for Presentation
This script safely demonstrates high-risk customer scenarios without affecting production data.
"""

import os
import sys
import django
from datetime import datetime

# Setup Django environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from churn_prediction.models import ChurnPrediction
from churn_prediction.churn_service import predict_customers

def create_demo_high_risk_customer():
    """
    Create a demo high-risk customer for presentation purposes
    """
    print("🎭 DEMO MODE: Creating High-Risk Customer for Presentation")
    print("=" * 60)
    
    # Demo customer data (safe, presentation-only)
    demo_customer_id = "DEMO_HIGH_RISK_CUSTOMER"
    
    # Check if demo customer already exists
    existing_demo = ChurnPrediction.objects.filter(customer_id=demo_customer_id).first()
    if existing_demo:
        print(f"✅ Demo customer already exists: {demo_customer_id}")
        print(f"   Current churn probability: {existing_demo.churn_probability:.1%}")
        print(f"   Risk segment: {existing_demo.risk_segment}")
        return existing_demo
    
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
        prediction_date=datetime.now(),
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
    
    print(f"✅ Created demo high-risk customer: {demo_customer_id}")
    print(f"   Churn probability: {demo_prediction.churn_probability:.1%}")
    print(f"   Risk segment: {demo_prediction.risk_segment}")
    print(f"   Volume change: {demo_prediction.predicted_volume_change_pct:.1f}%")
    print(f"   Revenue at risk: R{demo_prediction.potential_lost_revenue:,.2f}")
    
    return demo_prediction

def run_demo_prediction():
    """
    Run a demo prediction to show high-risk customer recommendations
    """
    print("\n🚀 Running Demo Prediction...")
    print("=" * 60)
    
    # Get the data path
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, '..', 'menilinks_combined_profit_expense_data_augmented.csv')
    
    # Use demo customer ID
    customer_ids = ["DEMO_HIGH_RISK_CUSTOMER"]
    
    try:
        # Run prediction
        predictions = predict_customers(data_path, customer_ids, "2024-05-31")
        
        if predictions:
            pred = predictions[0]
            print(f"✅ Demo prediction successful!")
            print(f"   Customer: {pred['customer_name']}")
            print(f"   Churn probability: {pred['churn_probability']:.1%}")
            print(f"   Risk segment: {pred['risk_segment']}")
            print(f"   Volume change: {pred['predicted_volume_change_pct']:.1f}%")
            
            if pred.get('recommendations'):
                print(f"\n📋 Generated {len(pred['recommendations'])} recommendations:")
                for i, rec in enumerate(pred['recommendations'], 1):
                    print(f"   {i}. {rec['action']} ({rec['priority']} priority)")
                    print(f"      Category: {rec['category']}")
                    print(f"      Success rate: {rec.get('success_probability', 0):.0%}")
                    print(f"      Cost: R{rec.get('estimated_cost_zar', 0):,.2f}")
                    print(f"      Expected revenue: R{rec.get('expected_recovered_revenue_zar', 0):,.2f}")
                    print(f"      ROI: {rec.get('roi_multiplier', 0):.1f}x")
                    print()
            else:
                print("⚠️  No recommendations generated")
        else:
            print("❌ Demo prediction failed")
            
    except Exception as e:
        print(f"❌ Error in demo prediction: {e}")

def cleanup_demo_customer():
    """
    Clean up demo customer after presentation
    """
    print("\n🧹 Cleaning up demo customer...")
    
    demo_customer = ChurnPrediction.objects.filter(
        customer_id__contains="DEMO_HIGH_RISK"
    ).first()
    
    if demo_customer:
        demo_customer.delete()
        print("✅ Demo customer cleaned up successfully")
    else:
        print("ℹ️  No demo customer found to clean up")

def main():
    """
    Main demo function
    """
    print("🎭 CHURN PREDICTION DEMO MODE")
    print("=" * 60)
    print("This script demonstrates high-risk customer scenarios for presentations.")
    print("All data is safe and can be easily cleaned up.")
    print()
    
    # Create demo customer
    demo_customer = create_demo_high_risk_customer()
    
    # Run demo prediction
    run_demo_prediction()
    
    print("\n" + "=" * 60)
    print("🎯 DEMO COMPLETE!")
    print("You can now view the high-risk customer in your BI platform.")
    print("To clean up after the presentation, run: cleanup_demo_customer()")
    print("=" * 60)

if __name__ == "__main__":
    main()
