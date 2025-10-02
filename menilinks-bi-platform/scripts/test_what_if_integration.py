#!/usr/bin/env python3
"""
Test script for What-If Scenario integration
"""

import os
import sys
import django
import requests
import json
from datetime import datetime

# Add the backend directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from django.conf import settings
from scenarios.what_if_service import what_if_service


def test_ml_module_initialization():
    """Test ML module initialization"""
    print("Testing ML module initialization...")
    
    try:
        # Check if ML module is available
        if what_if_service.ml_module is None:
            print("❌ ML module not initialized")
            return False
        
        print("✅ ML module initialized successfully")
        
        # Test model performance
        performance = what_if_service.get_model_performance()
        if 'error' in performance:
            print(f"❌ Error getting model performance: {performance['error']}")
            return False
        
        print("✅ Model performance retrieved successfully")
        print(f"   Profit Model R² Score: {performance['profit_model']['r2_score']:.4f}")
        print(f"   Duration Model R² Score: {performance['duration_model']['r2_score']:.4f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing ML module: {e}")
        return False


def test_chrome_price_data():
    """Test chrome price data loading"""
    print("\nTesting chrome price data...")
    
    try:
        data_path = os.path.join(settings.BASE_DIR, 'ml_models', 'data', 'menilinks_chrome_ore_prices.csv')
        
        if not os.path.exists(data_path):
            print("❌ Chrome price data file not found")
            return False
        
        import pandas as pd
        df = pd.read_csv(data_path)
        
        print(f"✅ Chrome price data loaded successfully")
        print(f"   Total records: {len(df)}")
        print(f"   Date range: {df['Date'].min()} to {df['Date'].max()}")
        print(f"   Price range: R{df['Chrome_Ore_Price_ZAR_per_tonne'].min():.2f} to R{df['Chrome_Ore_Price_ZAR_per_tonne'].max():.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing chrome price data: {e}")
        return False


def test_api_endpoints():
    """Test API endpoints"""
    print("\nTesting API endpoints...")
    
    base_url = "http://localhost:8000/api/v1"
    
    endpoints = [
        "/scenarios/scenarios/",
        "/scenarios/ml/model-info/",
        "/scenarios/data/chrome-prices/",
    ]
    
    for endpoint in endpoints:
        try:
            url = f"{base_url}{endpoint}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ {endpoint} - OK")
            else:
                print(f"❌ {endpoint} - Status: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ {endpoint} - Error: {e}")


def test_scenario_creation():
    """Test scenario creation and analysis"""
    print("\nTesting scenario creation and analysis...")
    
    try:
        # Create a test scenario
        from scenarios.models import Scenario
        from django.contrib.auth.models import User
        
        # Get or create a test user
        user, created = User.objects.get_or_create(
            username='test_user',
            defaults={'email': 'test@example.com'}
        )
        
        # Create a test scenario
        scenario = Scenario.objects.create(
            name="Test ML Scenario",
            description="Test scenario for ML integration",
            scenario_type="combined",
            start_date=datetime.now().date(),
            end_date=datetime.now().date(),
            created_by=user
        )
        
        print(f"✅ Test scenario created: {scenario.id}")
        
        # Test scenario analysis
        try:
            results = what_if_service.run_scenario_analysis(str(scenario.id))
            print("✅ Scenario analysis completed successfully")
            print(f"   Net Profit: R{results['analysis_results']['predictions']['net_profit']:.2f}")
            print(f"   Project Duration: {results['analysis_results']['predictions']['project_duration']:.1f} days")
            print(f"   Total Cost: R{results['analysis_results']['predictions']['total_cost']:.2f}")
            
        except Exception as e:
            print(f"❌ Scenario analysis failed: {e}")
        
        # Clean up
        scenario.delete()
        print("✅ Test scenario cleaned up")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing scenario creation: {e}")
        return False


def main():
    """Main test function"""
    print("=" * 60)
    print("What-If Scenario Integration Test")
    print("=" * 60)
    
    tests = [
        test_ml_module_initialization,
        test_chrome_price_data,
        test_api_endpoints,
        test_scenario_creation,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! What-If Scenario integration is working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    print("=" * 60)


if __name__ == "__main__":
    main() 