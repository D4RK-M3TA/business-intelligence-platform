"""
URL patterns for ML models API
"""
from django.urls import path
from . import views

app_name = 'ml_models'

urlpatterns = [
    path('', views.get_ml_models, name='ml_models_list'),
    path('predictions/', views.get_predictions, name='predictions_list'),
    path('project-prediction/', views.project_prediction, name='project_prediction'),
    path('analytics-dashboard/', views.get_analytics_dashboard, name='analytics_dashboard'),
    path('sales-forecast/', views.enhanced_sales_forecast, name='sales_forecast'),
    path('cost-optimization/', views.get_cost_recommendations, name='cost_optimization'),
    path('what-if-analysis/', views.analyze_scenario, name='what_if_analysis'),
    path('reports/', views.get_ml_reports, name='ml_reports'),
    path('reports/<int:report_id>/download/<str:format_type>/', views.download_ml_report, name='download_ml_report'),
    path('enhanced-sales-forecast/', views.enhanced_sales_forecast, name='enhanced_sales_forecast'),
    path('export-forecast-pdf/', views.export_forecast_pdf, name='export_forecast_pdf'),
]