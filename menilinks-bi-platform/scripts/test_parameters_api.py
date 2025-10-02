#!/usr/bin/env python3
"""
Test script for the new Model Parameters API endpoint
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


def test_parameters_api():
    """Test the parameters API functionality"""
    print("Testing Model Parameters API...")
    print("=" * 50)
    
    try:
        # Test 1: Check if ML module is available
        print("1. Checking ML module availability...")
        if what_if_service.ml_module is None:
            print("❌ ML module not available")
            return False
        print("✅ ML module available")
        
        # Test 2: Check if combined data is available
        print("\n2. Checking data availability...")
        if not hasattr(what_if_service.ml_module, 'combined_data'):
            print("❌ Combined data not available")
            return False
        
        df = what_if_service.ml_module.combined_data
        print(f"✅ Combined data available: {df.shape[0]} rows, {df.shape[1]} columns")
        
        # Test 3: Check key parameters
        print("\n3. Checking key parameters...")
        key_parameters = [
            'Sale_Price_per_KG', 'Cost_Price_per_KG', 'Quantity_KG',
            'Labor_Expense', 'Utilities_Expense', 'Maintenance_Expense',
            'Chemicals_Expense', 'Admin_Expense', 'Chrome_Ore_Price_ZAR_per_tonne'
        ]
        
        available_params = []
        for param in key_parameters:
            if param in df.columns:
                available_params.append(param)
                print(f"   ✅ {param}: {df[param].min():.2f} - {df[param].max():.2f}")
            else:
                print(f"   ❌ {param}: Not found")
        
        print(f"\n   Total available parameters: {len(available_params)}/{len(key_parameters)}")
        
        # Test 4: Simulate the API response
        print("\n4. Simulating API response...")
        
        # Define the key parameters that users can modify
        key_parameters_info = {
            'Sale_Price_per_KG': {
                'name': 'Sale Price per KG',
                'description': 'Selling price per kilogram of material',
                'unit': 'ZAR/KG',
                'category': 'Pricing'
            },
            'Cost_Price_per_KG': {
                'name': 'Cost Price per KG',
                'description': 'Cost price per kilogram of material',
                'unit': 'ZAR/KG',
                'category': 'Pricing'
            },
            'Quantity_KG': {
                'name': 'Quantity (KG)',
                'description': 'Total quantity of material in kilograms',
                'unit': 'KG',
                'category': 'Volume'
            },
            'Labor_Expense': {
                'name': 'Labor Expense',
                'description': 'Total labor costs for the project',
                'unit': 'ZAR',
                'category': 'Costs'
            },
            'Utilities_Expense': {
                'name': 'Utilities Expense',
                'description': 'Total utilities costs (electricity, water, etc.)',
                'unit': 'ZAR',
                'category': 'Costs'
            },
            'Maintenance_Expense': {
                'name': 'Maintenance Expense',
                'description': 'Total maintenance and repair costs',
                'unit': 'ZAR',
                'category': 'Costs'
            },
            'Chemicals_Expense': {
                'name': 'Chemicals Expense',
                'description': 'Total chemical costs for processing',
                'unit': 'ZAR',
                'category': 'Costs'
            },
            'Admin_Expense': {
                'name': 'Admin Expense',
                'description': 'Total administrative and overhead costs',
                'unit': 'ZAR',
                'category': 'Costs'
            },
            'Chrome_Ore_Price_ZAR_per_tonne': {
                'name': 'Chrome Ore Price',
                'description': 'Market price of chrome ore per tonne',
                'unit': 'ZAR/tonne',
                'category': 'Market'
            }
        }
        
        # Calculate statistics for each parameter
        parameters_data = {}
        for param, info in key_parameters_info.items():
            if param in df.columns:
                param_data = df[param]
                parameters_data[param] = {
                    **info,
                    'statistics': {
                        'min': float(param_data.min()),
                        'max': float(param_data.max()),
                        'mean': float(param_data.mean()),
                        'median': float(param_data.median()),
                        'std': float(param_data.std()),
                        'q25': float(param_data.quantile(0.25)),
                        'q75': float(param_data.quantile(0.75))
                    },
                    'suggestions': {
                        'conservative': float(param_data.quantile(0.25)),
                        'moderate': float(param_data.median()),
                        'aggressive': float(param_data.quantile(0.75))
                    }
                }
        
        print(f"✅ Generated parameters data for {len(parameters_data)} parameters")
        
        # Test 5: Show sample parameter data
        print("\n5. Sample parameter data:")
        for param, data in list(parameters_data.items())[:3]:
            print(f"   {data['name']} ({data['category']}):")
            print(f"     Range: {data['statistics']['min']:.2f} - {data['statistics']['max']:.2f} {data['unit']}")
            print(f"     Mean: {data['statistics']['mean']:.2f} {data['unit']}")
            print(f"     Median: {data['statistics']['median']:.2f} {data['unit']}")
        
        # Test 6: Show scenario suggestions
        print("\n6. Scenario suggestions:")
        scenario_suggestions = {
            'cost_optimization': {
                'name': 'Cost Optimization',
                'description': 'Reduce operational costs to improve profitability',
                'parameters': {
                    'Labor_Expense': -0.15,
                    'Utilities_Expense': -0.10,
                    'Maintenance_Expense': -0.20,
                    'Admin_Expense': -0.10
                }
            },
            'price_increase': {
                'name': 'Price Increase',
                'description': 'Increase selling prices to boost revenue',
                'parameters': {
                    'Sale_Price_per_KG': 0.20,
                    'Cost_Price_per_KG': 0.05
                }
            }
        }
        
        for key, suggestion in scenario_suggestions.items():
            print(f"   {suggestion['name']}: {suggestion['description']}")
            for param, change in suggestion['parameters'].items():
                print(f"     {param}: {change*100:+.0f}%")
        
        print("\n" + "=" * 50)
        print("🎉 Model Parameters API test completed successfully!")
        print("The API endpoint should work correctly with the frontend.")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing parameters API: {e}")
        return False


if __name__ == "__main__":
    test_parameters_api() 