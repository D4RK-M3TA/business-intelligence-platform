"""
URL patterns for churn prediction API
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views
from . import recommendation_views
from . import demo_views

app_name = 'churn_prediction'

# Create router for ViewSets
router = DefaultRouter()
router.register(r'predictions', views.ChurnPredictionViewSet, basename='churn_prediction')
router.register(r'retention-actions', views.CustomerRetentionActionViewSet, basename='retention_action')
router.register(r'alerts', views.ChurnAlertViewSet, basename='churn_alert')

urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
    
    # Custom API endpoints
    path('predict/', views.predict_churn, name='predict_churn'),
    path('predict-batch/', views.predict_churn_batch, name='predict_churn_batch'),
    path('dashboard/', views.churn_dashboard, name='churn_dashboard'),
    path('retrain/', views.retrain_model, name='retrain_model'),
    path('metrics/', views.churn_metrics, name='churn_metrics'),
    path('health/', views.health_check, name='health_check'),
    path('customers/', views.get_customers, name='get_customers'),
    path('alerts/<int:alert_id>/update/', views.update_alert_status, name='update_alert_status'),
    
    # Enhanced Recommendation Endpoints
    path('recommendations/', recommendation_views.get_medium_high_risk_recommendations, name='get_recommendations'),
    path('recommendations/<str:customer_id>/', recommendation_views.get_customer_specific_recommendations, name='get_customer_recommendations'),
    path('recommendations-insights/', recommendation_views.get_recommendation_insights, name='get_recommendation_insights'),
    
    # Demo Endpoints (Safe for presentations)
    path('demo/create/', demo_views.create_demo_high_risk_customer, name='create_demo_customer'),
    path('demo/cleanup/', demo_views.cleanup_demo_customer, name='cleanup_demo_customer'),
    path('demo/status/', demo_views.get_demo_status, name='get_demo_status'),

]
