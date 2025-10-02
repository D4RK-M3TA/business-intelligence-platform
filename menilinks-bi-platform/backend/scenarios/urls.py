from django.urls import path
from . import views

app_name = 'scenarios'

urlpatterns = [
    # Scenario management
    path('scenarios/', views.ScenarioListView.as_view(), name='scenario-list'),
    path('scenarios/create/', views.ScenarioCreateView.as_view(), name='scenario-create'),
    path('scenarios/<uuid:pk>/', views.ScenarioDetailView.as_view(), name='scenario-detail'),
    path('scenarios/<uuid:pk>/run/', views.ScenarioRunView.as_view(), name='scenario-run'),
    path('scenarios/<uuid:pk>/delete/', views.ScenarioDeleteView.as_view(), name='scenario-delete'),
    path('scenarios/create-custom/', views.CreateCustomScenarioView.as_view(), name='scenario-create-custom'),
    
    # Scenario variables
    path('variables/', views.ScenarioVariableListView.as_view(), name='variable-list'),
    path('variables/<uuid:pk>/', views.ScenarioVariableDetailView.as_view(), name='variable-detail'),
    
    # Scenario modifications
    path('modifications/', views.ScenarioModificationListView.as_view(), name='modification-list'),
    path('modifications/<uuid:pk>/', views.ScenarioModificationDetailView.as_view(), name='modification-detail'),
    
    # Cost scenarios
    path('cost-scenarios/', views.CostScenarioListView.as_view(), name='cost-scenario-list'),
    path('cost-scenarios/<uuid:pk>/', views.CostScenarioDetailView.as_view(), name='cost-scenario-detail'),
    
    # Price scenarios
    path('price-scenarios/', views.PriceScenarioListView.as_view(), name='price-scenario-list'),
    path('price-scenarios/<uuid:pk>/', views.PriceScenarioDetailView.as_view(), name='price-scenario-detail'),
    
    # Operational scenarios
    path('operational-scenarios/', views.OperationalScenarioListView.as_view(), name='operational-scenario-list'),
    path('operational-scenarios/<uuid:pk>/', views.OperationalScenarioDetailView.as_view(), name='operational-scenario-detail'),
    
    # Scenario results
    path('results/', views.ScenarioResultListView.as_view(), name='result-list'),
    path('results/<uuid:pk>/', views.ScenarioResultDetailView.as_view(), name='result-detail'),
    
    # Scenario comparisons
    path('comparisons/', views.ScenarioComparisonListView.as_view(), name='comparison-list'),
    path('comparisons/<uuid:pk>/', views.ScenarioComparisonDetailView.as_view(), name='comparison-detail'),
    
    # Sensitivity analysis
    path('sensitivity/', views.SensitivityAnalysisListView.as_view(), name='sensitivity-list'),
    path('sensitivity/<uuid:pk>/', views.SensitivityAnalysisDetailView.as_view(), name='sensitivity-detail'),
    
    # Analysis endpoints
    path('analyze/cost-impact/', views.CostImpactAnalysisView.as_view(), name='cost-impact-analysis'),
    path('analyze/price-impact/', views.PriceImpactAnalysisView.as_view(), name='price-impact-analysis'),
    path('analyze/operational-impact/', views.OperationalImpactAnalysisView.as_view(), name='operational-impact-analysis'),
    
    # ML Model and Data endpoints
    path('ml/model-info/', views.MLModelInfoView.as_view(), name='ml-model-info'),
    path('ml/parameters/', views.ModelParametersView.as_view(), name='model-parameters'),
    path('data/chrome-prices/', views.ChromePriceDataView.as_view(), name='chrome-price-data'),
    
    # Chatbot API endpoints
    path('whatif/', views.WhatIfScenarioAPIView.as_view(), name='whatif-scenario'),
] 