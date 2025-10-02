from django.urls import path
from . import views

urlpatterns = [
    # Project Prediction
    path('project-prediction/', views.project_prediction, name='project_prediction'),
    
    # What-If Scenarios
    path('what-if-scenarios/', views.what_if_scenarios, name='what_if_scenarios'),
    
    # Data Ingestion
    path('data-ingestion/upload/', views.upload_file, name='upload_file'),
    path('data-ingestion/process/<int:file_id>/', views.process_file, name='process_file'),
    path('data-ingestion/scan-invoice/<int:file_id>/', views.scan_invoice, name='scan_invoice'),
    path('data-ingestion/preview/<int:file_id>/', views.preview_file, name='preview_file'),
    
    # ML Models
    path('models/', views.get_models, name='get_models'),
    path('models/<int:model_id>/retrain/', views.retrain_model, name='retrain_model'),
    
    # Chatbot API endpoints
    path('forecast-sales/', views.SalesForecastView.as_view(), name='forecast-sales'),
    path('predict-duration/', views.ProjectDurationPredictionView.as_view(), name='predict-duration'),
    path('whatif/', views.WhatIfScenarioView.as_view(), name='whatif-scenario'),
] 