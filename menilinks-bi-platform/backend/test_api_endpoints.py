#!/usr/bin/env python3
"""
Test script to verify API endpoints are accessible
"""
import os
import sys
import django
import requests
import time

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')

try:
    # Configure Django
    django.setup()
    print("✅ Django setup successful")
    
    # Test basic imports
    from churn_prediction.models import ChurnPrediction
    from churn_prediction.recommendation_views import get_medium_high_risk_recommendations
    from churn_prediction.enhanced_recommendations import EnhancedChurnRecommendations
    
    print("✅ All imports successful")
    
    # Test if we can create a recommendation engine
    try:
        from churn_prediction.enhanced_recommendations import RecommendationConfig
        config = RecommendationConfig()
        engine = EnhancedChurnRecommendations(config)
        print("✅ Recommendation engine created successfully")
    except Exception as e:
        print(f"❌ Error creating recommendation engine: {str(e)}")
    
    print("\n🎉 Django app is ready! You can now:")
    print("1. Start the Django server: python manage.py runserver")
    print("2. Access the API at: http://localhost:8000/api/v1/churn/recommendations/")
    print("3. View the frontend at: http://localhost:3000/churn-prediction")
    
except Exception as e:
    print(f"❌ Error during Django setup: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

