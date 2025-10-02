from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'dashboards', views.DashboardViewSet)
router.register(r'widgets', views.WidgetViewSet)
router.register(r'layouts', views.LayoutViewSet)
router.register(r'kpis', views.KPIViewSet)

urlpatterns = [
    # Frontend dashboard endpoints (must come before router)
    path('kpis/', views.DashboardKPIsView.as_view(), name='dashboard-kpis'),
    path('widgets/', views.DashboardWidgetsView.as_view(), name='dashboard-widgets'),
    path('dashboards/', views.DashboardDashboardsView.as_view(), name='dashboard-list'),
    
    # Router URLs (must come after specific endpoints)
    path('', include(router.urls)),
    
    # Dashboard management endpoints
    path('dashboards/<uuid:pk>/clone/', views.CloneDashboardView.as_view(), name='clone-dashboard'),
    path('dashboards/<uuid:pk>/share/', views.ShareDashboardView.as_view(), name='share-dashboard'),
    path('dashboards/<uuid:pk>/export/', views.ExportDashboardView.as_view(), name='export-dashboard'),
    path('dashboards/<uuid:pk>/import/', views.ImportDashboardView.as_view(), name='import-dashboard'),
    
    # Widget management endpoints
    path('widgets/<uuid:pk>/configure/', views.ConfigureWidgetView.as_view(), name='configure-widget'),
    path('widgets/<uuid:pk>/data/', views.WidgetDataView.as_view(), name='widget-data'),
    path('widgets/<uuid:pk>/refresh/', views.RefreshWidgetView.as_view(), name='refresh-widget'),
    
    # Dashboard templates
    path('templates/', views.DashboardTemplatesView.as_view(), name='dashboard-templates'),
    path('templates/<uuid:pk>/apply/', views.ApplyTemplateView.as_view(), name='apply-template'),
    path('templates/<uuid:pk>/customize/', views.CustomizeTemplateView.as_view(), name='customize-template'),
    
    # Dashboard analytics
    path('analytics/usage/', views.DashboardUsageView.as_view(), name='dashboard-usage'),
    path('analytics/performance/', views.DashboardPerformanceView.as_view(), name='dashboard-performance'),
    path('analytics/popular/', views.PopularDashboardsView.as_view(), name='popular-dashboards'),
    
    # Real-time dashboard updates
    path('realtime/updates/', views.RealtimeUpdatesView.as_view(), name='realtime-updates'),
    path('realtime/subscribe/', views.SubscribeToUpdatesView.as_view(), name='subscribe-updates'),
    
    # Dashboard permissions
    path('permissions/', views.DashboardPermissionsView.as_view(), name='dashboard-permissions'),
    path('permissions/<uuid:pk>/users/', views.DashboardUserPermissionsView.as_view(), name='dashboard-user-permissions'),
    path('permissions/<uuid:pk>/roles/', views.DashboardRolePermissionsView.as_view(), name='dashboard-role-permissions'),
    
    # Dashboard scheduling
    path('scheduling/', views.DashboardSchedulingView.as_view(), name='dashboard-scheduling'),
    path('scheduling/<uuid:pk>/schedule/', views.ScheduleDashboardView.as_view(), name='schedule-dashboard'),
    path('scheduling/<uuid:pk>/unschedule/', views.UnscheduleDashboardView.as_view(), name='unschedule-dashboard'),
] 