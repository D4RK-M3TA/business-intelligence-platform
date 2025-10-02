#!/usr/bin/env python3
"""
Direct test of prediction logic without Django server
"""

import os
import sys
from datetime import datetime, timedelta

# Add the backend path
sys.path.append('/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend')

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
import django
django.setup()

from ml_models.prediction_service import ProjectPredictionService

def test_prediction():
    print("Testing prediction service directly...")
    
    service = ProjectPredictionService()
    
    # Test parameters
    task_type = "Loading"
    load_count = 10
    material_status = "Crushed"
    start_date = datetime(2024, 1, 1)
    
    print(f"Input: {task_type}, {load_count} loads, {material_status}, {start_date}")
    
    try:
        duration, cost = service.predict_project(task_type, load_count, material_status, start_date)
        print(f"Duration: {duration} days")
        print(f"Cost: R{cost:,.2f}")
        
        # Calculate end date
        predicted_duration_days = int(round(float(duration)))
        predicted_end_date = (start_date + timedelta(days=predicted_duration_days)).strftime('%Y-%m-%d')
        
        print(f"Predicted duration (integer): {predicted_duration_days} days")
        print(f"Predicted end date: {predicted_end_date}")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = test_prediction()
    if success:
        print("✅ Direct prediction test passed!")
    else:
        print("❌ Direct prediction test failed!")







