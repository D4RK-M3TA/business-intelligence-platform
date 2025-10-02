from django.urls import path
from . import views
from . import api_views

app_name = 'alerts'

urlpatterns = [
    # Alert rules
    path('rules/', views.AlertRuleListView.as_view(), name='rule-list'),
    path('rules/<uuid:pk>/', views.AlertRuleDetailView.as_view(), name='rule-detail'),
    path('rules/<uuid:pk>/enable/', views.AlertRuleEnableView.as_view(), name='rule-enable'),
    path('rules/<uuid:pk>/disable/', views.AlertRuleDisableView.as_view(), name='rule-disable'),
    
    # Alerts
    path('alerts/', views.AlertListView.as_view(), name='alert-list'),
    path('alerts/<uuid:pk>/', views.AlertDetailView.as_view(), name='alert-detail'),
    path('alerts/<uuid:pk>/acknowledge/', views.AlertAcknowledgeView.as_view(), name='alert-acknowledge'),
    path('alerts/<uuid:pk>/resolve/', views.AlertResolveView.as_view(), name='alert-resolve'),
    
    # Alert notifications
    path('notifications/', views.AlertNotificationListView.as_view(), name='notification-list'),
    path('notifications/<uuid:pk>/', views.AlertNotificationDetailView.as_view(), name='notification-detail'),
    path('notifications/<uuid:pk>/test/', views.AlertNotificationTestView.as_view(), name='notification-test'),
    
    # Alert deliveries
    path('deliveries/', views.AlertDeliveryListView.as_view(), name='delivery-list'),
    path('deliveries/<uuid:pk>/', views.AlertDeliveryDetailView.as_view(), name='delivery-detail'),
    
    # Alert escalations
    path('escalations/', views.AlertEscalationListView.as_view(), name='escalation-list'),
    path('escalations/<uuid:pk>/', views.AlertEscalationDetailView.as_view(), name='escalation-detail'),
    
    # Alert suppressions
    path('suppressions/', views.AlertSuppressionListView.as_view(), name='suppression-list'),
    path('suppressions/<uuid:pk>/', views.AlertSuppressionDetailView.as_view(), name='suppression-detail'),
    
    # Alert templates
    path('templates/', views.AlertTemplateListView.as_view(), name='template-list'),
    path('templates/<uuid:pk>/', views.AlertTemplateDetailView.as_view(), name='template-detail'),
    
    # Alert analytics
    path('analytics/', views.AlertAnalyticsListView.as_view(), name='analytics-list'),
    path('analytics/<uuid:pk>/', views.AlertAnalyticsDetailView.as_view(), name='analytics-detail'),
    
    # Alert dashboards
    path('dashboards/', views.AlertDashboardListView.as_view(), name='dashboard-list'),
    path('dashboards/<uuid:pk>/', views.AlertDashboardDetailView.as_view(), name='dashboard-detail'),
    
    # Alert management
    path('management/bulk-acknowledge/', views.BulkAcknowledgeView.as_view(), name='bulk-acknowledge'),
    path('management/bulk-resolve/', views.BulkResolveView.as_view(), name='bulk-resolve'),
    path('management/clear-old/', views.ClearOldAlertsView.as_view(), name='clear-old-alerts'),
    
    # Alert statistics
    path('stats/summary/', views.AlertSummaryView.as_view(), name='alert-summary'),
    path('stats/by-severity/', views.AlertBySeverityView.as_view(), name='alert-by-severity'),
    path('stats/by-type/', views.AlertByTypeView.as_view(), name='alert-by-type'),
    path('stats/response-times/', views.AlertResponseTimesView.as_view(), name='alert-response-times'),
    
    # New API endpoints for real data integration
    path('api/summary/', api_views.alert_summary, name='api-alert-summary'),
    path('api/active/', api_views.active_alerts, name='api-active-alerts'),
    path('api/history/', api_views.alert_history, name='api-alert-history'),
    path('api/categories/', api_views.alert_categories, name='api-alert-categories'),
    path('api/severities/', api_views.alert_severities, name='api-alert-severities'),
    path('api/generate/', api_views.generate_alerts, name='api-generate-alerts'),
    path('api/<uuid:alert_id>/acknowledge/', api_views.acknowledge_alert, name='api-acknowledge-alert'),
    path('api/<uuid:alert_id>/resolve/', api_views.resolve_alert, name='api-resolve-alert'),
    path('api/bulk-acknowledge/', api_views.bulk_acknowledge, name='api-bulk-acknowledge'),
] 