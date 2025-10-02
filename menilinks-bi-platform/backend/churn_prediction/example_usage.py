#!/usr/bin/env python3
"""
Example Usage of Customer Churn Prediction Module
Demonstrates the complete workflow from training to predictions
"""

import pandas as pd
import json
from datetime import datetime
from churn_service import ChurnModel, ChurnConfig, train, predict_customers
from simple_visualization import create_simple_charts

def main():
    """Demonstrate the complete churn prediction workflow"""
    
    print("="*60)
    print("CUSTOMER CHURN PREDICTION - EXAMPLE USAGE")
    print("="*60)
    
    # Step 1: Train the model
    print("\n1. Training the churn prediction model...")
    try:
        model, results = train()
        print(f"✅ Model trained successfully!")
        print(f"   AUC Score: {results['final_auc']:.4f}")
        print(f"   Model Version: {results['model_version']}")
        print(f"   Training Date: {results['training_date']}")
    except Exception as e:
        print(f"❌ Training failed: {str(e)}")
        return
    
    # Step 2: Make predictions for specific customers
    print("\n2. Making predictions for sample customers...")
    
    # Get some sample customers from the data
    df = pd.read_csv('menilinks_combined_profit_expense_data.csv')
    sample_customers = df['Customer'].unique()[:5].tolist()
    
    try:
        predictions = predict_customers(sample_customers, '2024-12-01')
        
        print(f"✅ Predictions generated for {len(predictions)} customers")
        
        # Display predictions
        for i, pred in enumerate(predictions, 1):
            print(f"\n   Customer {i}: {pred['customer_id']}")
            print(f"   ├─ Churn Probability: {pred['churn_probability']:.1%}")
            print(f"   ├─ Risk Segment: {pred['risk_segment']}")
            print(f"   ├─ Top Driver: {pred['top_drivers'][0]['feature']}")
            if pred['recommendations']:
                print(f"   └─ Recommendation: {pred['recommendations'][0]['action']}")
            else:
                print(f"   └─ No specific recommendations")
                
    except Exception as e:
        print(f"❌ Prediction failed: {str(e)}")
        return
    
    # Step 3: Analyze risk distribution
    print("\n3. Analyzing risk distribution...")
    
    # Get predictions for all customers
    all_customers = df['Customer'].unique().tolist()
    try:
        all_predictions = predict_customers(all_customers, '2024-12-01')
        predictions_df = pd.DataFrame(all_predictions)
        
        # Risk segment analysis
        risk_counts = predictions_df['risk_segment'].value_counts()
        print(f"✅ Risk distribution analysis:")
        for segment, count in risk_counts.items():
            percentage = count / len(predictions_df) * 100
            print(f"   {segment} Risk: {count} customers ({percentage:.1f}%)")
        
        # High-risk customer analysis
        high_risk = predictions_df[predictions_df['risk_segment'] == 'High']
        if len(high_risk) > 0:
            print(f"\n   Top 3 High-Risk Customers:")
            for i, (_, customer) in enumerate(high_risk.head(3).iterrows(), 1):
                print(f"   {i}. {customer['customer_id']} ({customer['churn_probability']:.1%})")
        
    except Exception as e:
        print(f"❌ Risk analysis failed: {str(e)}")
        return
    
    # Step 4: Business impact calculation
    print("\n4. Calculating business impact...")
    
    try:
        total_roi = 0
        total_cost = 0
        total_revenue = 0
        
        for _, customer in high_risk.iterrows():
            for rec in customer['recommendations']:
                total_cost += rec['estimated_cost_zar']
                total_revenue += rec['expected_recovered_revenue_zar']
                total_roi += rec['expected_recovered_revenue_zar'] - rec['estimated_cost_zar']
        
        print(f"✅ Business impact analysis:")
        print(f"   High-risk customers: {len(high_risk)}")
        print(f"   Total retention cost: ZAR {total_cost:,.0f}")
        print(f"   Expected recovered revenue: ZAR {total_revenue:,.0f}")
        print(f"   Total ROI: ZAR {total_roi:,.0f}")
        if total_cost > 0:
            print(f"   ROI percentage: {(total_roi/total_cost)*100:.1f}%")
        
    except Exception as e:
        print(f"❌ Business impact calculation failed: {str(e)}")
        return
    
    # Step 5: Save results
    print("\n5. Saving results...")
    
    try:
        # Save predictions to CSV
        predictions_df.to_csv('example_predictions.csv', index=False)
        
        # Generate comprehensive visualizations
        print("\n6. Generating visualizations...")
        try:
            # Load original data for visualization
            data_df = pd.read_csv('menilinks_combined_profit_expense_data.csv')
            
                    # Create visualizations
            charts = create_simple_charts(predictions_df, data_df, 'charts')
            
            print("✅ Visualizations generated successfully!")
            print("📊 Charts saved to 'charts/' directory:")
            print("  - risk_analysis.png")
            print("  - feature_importance.png")
            print("  - business_impact.png")
            print("  - customer_behavior.png")
            print("  - temporal_analysis.png")
            print("  - churn_dashboard.html (interactive)")
            print("  - interactive_dashboard.html")
            print("  - visualization_report.html (complete report)")
            
        except Exception as e:
            print(f"❌ Visualization generation failed: {str(e)}")
        
        # Save summary report
        summary = {
            'execution_date': datetime.now().isoformat(),
            'model_version': results['model_version'],
            'model_performance': {
                'auc_score': results['final_auc'],
                'cv_auc_mean': results['cv_auc_mean'],
                'cv_auc_std': results['cv_auc_std']
            },
            'predictions_summary': {
                'total_customers': len(predictions_df),
                'high_risk_count': len(high_risk),
                'medium_risk_count': len(predictions_df[predictions_df['risk_segment'] == 'Medium']),
                'low_risk_count': len(predictions_df[predictions_df['risk_segment'] == 'Low'])
            },
            'business_impact': {
                'total_retention_cost': total_cost,
                'expected_recovered_revenue': total_revenue,
                'total_roi': total_roi,
                'roi_percentage': (total_roi/total_cost)*100 if total_cost > 0 else 0
            }
        }
        
        with open('example_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"✅ Results saved:")
        print(f"   Predictions: example_predictions.csv")
        print(f"   Summary: example_summary.json")
        
    except Exception as e:
        print(f"❌ Saving results failed: {str(e)}")
        return
    
    # Step 6: Next steps
    print("\n" + "="*60)
    print("WORKFLOW COMPLETED SUCCESSFULLY!")
    print("="*60)
    
    print("\nNext Steps:")
    print("1. Review high-risk customers in example_predictions.csv")
    print("2. Implement retention strategies based on recommendations")
    print("3. Monitor model performance and retrain monthly")
    print("4. Integrate with CRM for automated actions")
    print("5. Set up alerts for new high-risk customers")
    
    print("\nFiles generated:")
    print("- churn_model.joblib: Trained model")
    print("- scaler.joblib: Feature scaler")
    print("- churn_features.json: Feature configuration")
    print("- training_results.json: Training metrics")
    print("- example_predictions.csv: Customer predictions")
    print("- example_summary.json: Summary report")
    print("- charts/ directory: Comprehensive visualizations")
    
    print("\nAPI Integration:")
    print("Use the Django views in django_views.py to integrate with your web application")
    print("Use the Airflow DAG in airflow_dag_example.py for automated training")

if __name__ == "__main__":
    main()
