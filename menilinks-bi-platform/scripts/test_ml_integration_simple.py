#!/usr/bin/env python3
"""
Simple test script for What-If Scenario ML integration
"""

import os
import sys
import django

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from django.conf import settings
from scenarios.what_if_service import what_if_service


def test_ml_module():
    """Test ML module functionality"""
    print("Testing ML Module Integration...")
    print("=" * 50)
    
    # Test 1: Check if ML module is initialized
    print("1. Checking ML module initialization...")
    if what_if_service.ml_module is None:
        print("❌ ML module not initialized")
        return False
    print("✅ ML module initialized successfully")
    
    # Test 2: Check model performance
    print("\n2. Checking model performance...")
    performance = what_if_service.get_model_performance()
    if 'error' in performance:
        print(f"❌ Error getting model performance: {performance['error']}")
        return False
    
    print("✅ Model performance retrieved successfully")
    print(f"   Profit Model R² Score: {performance['profit_model']['r2_score']:.4f}")
    print(f"   Profit Model RMSE: {performance['profit_model']['rmse']:.2f}")
    print(f"   Duration Model R² Score: {performance['duration_model']['r2_score']:.4f}")
    print(f"   Duration Model RMSE: {performance['duration_model']['rmse']:.2f}")
    
    # Test 3: Check feature importance
    print("\n3. Checking feature importance...")
    importance = what_if_service.get_feature_importance()
    if 'error' in importance:
        print(f"❌ Error getting feature importance: {importance['error']}")
        return False
    
    print("✅ Feature importance retrieved successfully")
    print("   Top 5 Profit Model Features:")
    profit_features = list(importance['profit_model'].items())[:5]
    for feature, imp in profit_features:
        print(f"     {feature}: {imp:.4f}")
    
    print("   Top 5 Duration Model Features:")
    duration_features = list(importance['duration_model'].items())[:5]
    for feature, imp in duration_features:
        print(f"     {feature}: {imp:.4f}")
    
    # Test 4: Check chrome price data
    print("\n4. Checking chrome price data...")
    data_path = os.path.join(settings.BASE_DIR, 'ml_models', 'data', 'menilinks_chrome_ore_prices.csv')
    
    if not os.path.exists(data_path):
        print("❌ Chrome price data file not found")
        return False
    
    import pandas as pd
    df = pd.read_csv(data_path)
    
    print("✅ Chrome price data loaded successfully")
    print(f"   Total records: {len(df)}")
    print(f"   Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"   Price range: R{df['Chrome_Ore_Price_ZAR_per_tonne'].min():.2f} to R{df['Chrome_Ore_Price_ZAR_per_tonne'].max():.2f}")
    print(f"   Average price: R{df['Chrome_Ore_Price_ZAR_per_tonne'].mean():.2f}")
    
    # Test 5: Test scenario simulation
    print("\n5. Testing scenario simulation...")
    try:
        # Create a test scenario
        base_scenario = {
            'Sale_Price_per_KG': 100.0,
            'Cost_Price_per_KG': 60.0,
            'Quantity_KG': 1000.0,
            'Labor_Expense': 5000.0,
            'Utilities_Expense': 3000.0,
            'Maintenance_Expense': 2000.0,
            'Chemicals_Expense': 1500.0,
            'Admin_Expense': 1000.0,
            'Chrome_Ore_Price_ZAR_per_tonne': 3000.0
        }
        
        # Test changes
        changes = {
            'Labor_Expense': 0.2,  # 20% increase
            'Sale_Price_per_KG': 0.15,  # 15% increase
            'Quantity_KG': 0.1  # 10% increase
        }
        
        results = what_if_service.ml_module.simulate_what_if_change(base_scenario, changes)
        
        print("✅ Scenario simulation completed successfully")
        print(f"   Net Profit: R{results['predictions']['net_profit']:.2f}")
        print(f"   Project Duration: {results['predictions']['project_duration']:.1f} days")
        print(f"   Total Cost: R{results['predictions']['total_cost']:.2f}")
        print(f"   Changes Applied: {results['changes_applied']}")
        
    except Exception as e:
        print(f"❌ Error in scenario simulation: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All ML integration tests passed!")
    print("The What-If Scenario ML module is working correctly.")
    print("=" * 50)
    
    return True


if __name__ == "__main__":
    test_ml_module() 