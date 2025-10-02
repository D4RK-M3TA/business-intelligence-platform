#!/usr/bin/env python3
"""
Script to update existing churn predictions with correct risk classifications
based on the new thresholds: 0%-39% Low, 40%-69% Medium, 70%-100% High
"""

import pandas as pd
import os

def classify_risk(churn_probability):
    """
    Classify risk based on new thresholds
    """
    if churn_probability >= 0.7:
        return "high"
    elif churn_probability >= 0.4:
        return "medium"
    else:
        return "low"

def update_csv_predictions(csv_file):
    """
    Update risk classifications in CSV prediction files
    """
    if not os.path.exists(csv_file):
        print(f"File {csv_file} not found, skipping...")
        return
    
    print(f"Processing {csv_file}...")
    
    # Read the CSV
    df = pd.read_csv(csv_file)
    
    # Check if risk_segment column exists
    if 'risk_segment' not in df.columns:
        print(f"No risk_segment column found in {csv_file}, skipping...")
        return
    
    # Count current classifications
    print(f"Current risk distribution in {csv_file}:")
    print(df['risk_segment'].value_counts())
    
    # Update risk classifications
    updated_count = 0
    for idx, row in df.iterrows():
        old_risk = row['risk_segment']
        new_risk = classify_risk(row['churn_probability'])
        
        if old_risk != new_risk:
            df.at[idx, 'risk_segment'] = new_risk
            updated_count += 1
            print(f"  Updated {row.get('customer_name', row.get('customer_id', 'Unknown'))}: "
                  f"{old_risk} -> {new_risk} (prob: {row['churn_probability']:.1%})")
    
    if updated_count > 0:
        # Create backup
        backup_file = csv_file.replace('.csv', '_backup.csv')
        df_backup = pd.read_csv(csv_file)
        df_backup.to_csv(backup_file, index=False)
        print(f"  Backup created: {backup_file}")
        
        # Save updated file
        df.to_csv(csv_file, index=False)
        print(f"  Updated {updated_count} records in {csv_file}")
        
        # Show new distribution
        print(f"New risk distribution in {csv_file}:")
        print(df['risk_segment'].value_counts())
    else:
        print(f"  No updates needed for {csv_file}")

def main():
    """Main function to update all prediction files"""
    print("Updating Churn Risk Classifications")
    print("=" * 50)
    print("New Thresholds:")
    print("  Low Risk:    0% - 39%")
    print("  Medium Risk: 40% - 69%")
    print("  High Risk:   70% - 100%")
    print("=" * 50)
    
    # List of CSV files to update
    csv_files = [
        'churn_predictions_no_june2025.csv',
        'fixed_churn_predictions.csv',
        'churn_predictions_june22_cutoff.csv'
    ]
    
    for csv_file in csv_files:
        update_csv_predictions(csv_file)
        print()
    
    print("Update complete!")

if __name__ == "__main__":
    main()
