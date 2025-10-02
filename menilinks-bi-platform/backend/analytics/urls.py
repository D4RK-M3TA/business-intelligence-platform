from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    # KPI endpoints
    path('kpis/', views.KPIListView.as_view(), name='kpi-list'),
    path('kpis/<uuid:pk>/', views.KPIDetailView.as_view(), name='kpi-detail'),
    path('kpis/<uuid:pk>/measurements/', views.KPIMeasurementListView.as_view(), name='kpi-measurements'),
    
    # Dashboard endpoints
    path('dashboards/', views.DashboardListView.as_view(), name='dashboard-list'),
    path('dashboards/<uuid:pk>/', views.DashboardDetailView.as_view(), name='dashboard-detail'),
    path('dashboards/<uuid:pk>/widgets/', views.DashboardWidgetListView.as_view(), name='dashboard-widgets'),
    
    # Predictive models
    path('models/', views.PredictiveModelListView.as_view(), name='model-list'),
    path('models/<uuid:pk>/', views.PredictiveModelDetailView.as_view(), name='model-detail'),
    path('models/<uuid:pk>/predict/', views.PredictionCreateView.as_view(), name='model-predict'),
    
    # Anomaly detection
    path('anomalies/', views.AnomalyDetectionListView.as_view(), name='anomaly-list'),
    path('anomalies/<uuid:pk>/', views.AnomalyDetectionDetailView.as_view(), name='anomaly-detail'),
    path('anomalies/<uuid:pk>/alerts/', views.AnomalyAlertListView.as_view(), name='anomaly-alerts'),
    
    # Trend analysis
    path('trends/', views.TrendAnalysisListView.as_view(), name='trend-list'),
    path('trends/<uuid:pk>/', views.TrendAnalysisDetailView.as_view(), name='trend-detail'),
    
    # Analytics data
    path('data/kpi-summary/', views.KPISummaryView.as_view(), name='kpi-summary'),
    path('data/performance-metrics/', views.PerformanceMetricsView.as_view(), name='performance-metrics'),
    path('data/trend-analysis/', views.TrendAnalysisView.as_view(), name='trend-analysis'),
    path('data/funnel-analysis/', views.FunnelAnalysisView.as_view(), name='funnel-analysis'),
    
    # Chatbot API endpoints
    path('kpi/', views.KPIQueryView.as_view(), name='kpi-query'),
    path('anomalies/', views.AnomalyQueryView.as_view(), name='anomaly-query'),
] 