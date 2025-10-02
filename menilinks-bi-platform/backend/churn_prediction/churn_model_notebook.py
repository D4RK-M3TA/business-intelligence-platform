#!/usr/bin/env python3
"""
Customer Churn Prediction Model - Menilinks Mining Pty
Python script version of the Jupyter notebook for EDA, training, and evaluation
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

from churn_service import ChurnModel, ChurnConfig, ChurnFeatureEngineer
import shap
import joblib
import json
from datetime import datetime, timedelta

def main():
    """Main function to run the complete analysis"""
    
    print("="*60)
    print("CUSTOMER CHURN PREDICTION ANALYSIS")
    print("="*60)
    
    # 1. Data Loading and Initial Exploration
    print("\n1. Loading and exploring data...")
    df = pd.read_csv('menilinks_combined_profit_expense_data.csv')
    print(f"Dataset shape: {df.shape}")
    print(f"Number of unique customers: {df['Customer'].nunique()}")
    
    # Convert date column
    df['Sale_Date'] = pd.to_datetime(df['Sale_Date'])
    print(f"Date range: {df['Sale_Date'].min()} to {df['Sale_Date'].max()}")
    
    # Basic statistics
    print("\nBasic statistics:")
    print(df.describe())
    
    # 2. Customer Analysis
    print("\n2. Analyzing customer behavior...")
    customer_stats = df.groupby('Customer').agg({
        'Quantity_KG': ['count', 'sum', 'mean'],
        'Revenue': ['sum', 'mean'],
        'Net_Profit': ['sum', 'mean']
    }).round(2)
    
    customer_stats.columns = ['_'.join(col).strip() for col in customer_stats.columns]
    
    print(f"Average orders per customer: {customer_stats['Quantity_KG_count'].mean():.1f}")
    print(f"Average revenue per customer: ZAR {customer_stats['Revenue_sum'].mean():,.0f}")
    print(f"Average profit per customer: ZAR {customer_stats['Net_Profit_sum'].mean():,.0f}")
    
    # 3. Feature Engineering
    print("\n3. Engineering features...")
    config = ChurnConfig()
    feature_engineer = ChurnFeatureEngineer(config)
    
    as_of_date = '2024-12-01'
    
    # Create target variable
    target_df = feature_engineer.create_target_variable(df, as_of_date)
    print(f"Churn rate: {target_df['churn_label'].mean():.2%}")
    print(f"Number of churned customers: {target_df['churn_label'].sum()}")
    
    # Engineer features
    features_df = feature_engineer.engineer_features(df, as_of_date)
    print(f"Engineered {len(features_df.columns)} features")
    
    # Merge with target
    model_data = features_df.merge(target_df[['Customer', 'churn_label', 'volume_change_pct']], 
                                 on='Customer', how='inner')
    
    print(f"Final dataset shape: {model_data.shape}")
    
    # 4. Model Training
    print("\n4. Training churn prediction model...")
    model = ChurnModel(config)
    training_results = model.train('menilinks_combined_profit_expense_data.csv', as_of_date)
    
    print(f"Model training completed!")
    print(f"AUC Score: {training_results['final_auc']:.4f}")
    print(f"Cross-validation AUC: {training_results['cv_auc_mean']:.4f} ± {training_results['cv_auc_std']:.4f}")
    
    # 5. Feature Importance Analysis
    print("\n5. Analyzing feature importance...")
    feature_importance = pd.DataFrame(training_results['feature_importance'])
    print("\nTop 10 Most Important Features:")
    for i, (_, row) in enumerate(feature_importance.head(10).iterrows()):
        print(f"{i+1:2d}. {row['feature']}: {row['importance']:.4f}")
    
    # 6. Generate Predictions
    print("\n6. Generating predictions for all customers...")
    all_customers = model_data['Customer'].tolist()
    predictions = model.predict_customers('menilinks_combined_profit_expense_data.csv', 
                                        all_customers, as_of_date)
    
    predictions_df = pd.DataFrame(predictions)
    
    # Risk segment analysis
    risk_counts = predictions_df['risk_segment'].value_counts()
    print(f"\nRisk Segment Distribution:")
    for segment, count in risk_counts.items():
        print(f"  {segment}: {count} customers ({count/len(predictions_df)*100:.1f}%)")
    
    # 7. High-Risk Customer Analysis
    print("\n7. Analyzing high-risk customers...")
    high_risk = predictions_df[predictions_df['risk_segment'] == 'High'].copy()
    high_risk = high_risk.sort_values('churn_probability', ascending=False)
    
    print(f"\nTop 5 High-Risk Customers:")
    for i, (_, customer) in enumerate(high_risk.head(5).iterrows()):
        print(f"\n{i+1}. {customer['customer_id']}:")
        print(f"   Churn Probability: {customer['churn_probability']:.1%}")
        print(f"   Top Driver: {customer['top_drivers'][0]['feature']}")
        if customer['recommendations']:
            print(f"   Recommendation: {customer['recommendations'][0]['action']}")
    
    # 8. Business Impact Analysis
    print("\n8. Calculating business impact...")
    total_roi = 0
    total_cost = 0
    total_revenue = 0
    
    for _, customer in high_risk.iterrows():
        for rec in customer['recommendations']:
            total_cost += rec['estimated_cost_zar']
            total_revenue += rec['expected_recovered_revenue_zar']
            total_roi += rec['expected_recovered_revenue_zar'] - rec['estimated_cost_zar']
    
    print(f"Total retention cost: ZAR {total_cost:,.0f}")
    print(f"Expected recovered revenue: ZAR {total_revenue:,.0f}")
    print(f"Total ROI: ZAR {total_roi:,.0f}")
    print(f"ROI percentage: {(total_roi/total_cost)*100:.1f}%")
    
    # 9. Save Model Artifacts
    print("\n9. Saving model artifacts...")
    model.save_model('churn_model.joblib', 'scaler.joblib', 'churn_features.json')
    
    # Save predictions to CSV
    predictions_df.to_csv('churn_predictions.csv', index=False)
    print("Predictions saved to churn_predictions.csv")
    
    # 10. Summary
    print("\n" + "="*60)
    print("ANALYSIS SUMMARY")
    print("="*60)
    print(f"Total customers analyzed: {len(predictions_df)}")
    print(f"High-risk customers identified: {len(high_risk)}")
    print(f"Model performance (AUC): {training_results['final_auc']:.4f}")
    print(f"Potential revenue at risk: ZAR {total_revenue:,.0f}")
    print(f"Recommended retention budget: ZAR {total_cost:,.0f}")
    print(f"Expected ROI: ZAR {total_roi:,.0f}")
    
    print("\nNext Steps:")
    print("1. Review high-risk customers and implement retention strategies")
    print("2. Monitor model performance and retrain monthly")
    print("3. Collect feedback on prediction accuracy")
    print("4. Integrate with CRM for automated actions")
    
    return model, predictions_df, training_results

if __name__ == "__main__":
    model, predictions, results = main()
