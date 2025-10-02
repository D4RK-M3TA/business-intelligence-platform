from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'sources', views.DataSourceViewSet)
router.register(r'weighbridge-logs', views.WeighbridgeLogViewSet)
router.register(r'crush-status', views.CrushStatusViewSet)
router.register(r'expenses', views.ExpenseViewSet)
router.register(r'sales', views.SalesDataViewSet)
router.register(r'uploads', views.DataUploadViewSet)
router.register(r'validation-rules', views.DataValidationRuleViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # Data upload endpoints
    path('upload/csv/', views.CSVUploadView.as_view(), name='csv-upload'),
    path('upload/excel/', views.ExcelUploadView.as_view(), name='excel-upload'),
    path('upload/validate/', views.DataValidationView.as_view(), name='data-validation'),
    
    # Data export endpoints
    path('export/weighbridge/', views.ExportWeighbridgeView.as_view(), name='export-weighbridge'),
    path('export/crush/', views.ExportCrushView.as_view(), name='export-crush'),
    path('export/expenses/', views.ExportExpensesView.as_view(), name='export-expenses'),
    path('export/sales/', views.ExportSalesView.as_view(), name='export-sales'),
    
    # Data quality endpoints
    path('quality/check/', views.DataQualityCheckView.as_view(), name='data-quality-check'),
    path('quality/report/', views.DataQualityReportView.as_view(), name='data-quality-report'),
    
    # Real-time data endpoints
    path('realtime/weighbridge/', views.RealtimeWeighbridgeView.as_view(), name='realtime-weighbridge'),
    path('realtime/crush/', views.RealtimeCrushView.as_view(), name='realtime-crush'),
    
    # Data analytics endpoints
    path('analytics/summary/', views.DataSummaryView.as_view(), name='data-summary'),
    path('analytics/trends/', views.DataTrendsView.as_view(), name='data-trends'),
    path('analytics/comparison/', views.DataComparisonView.as_view(), name='data-comparison'),
    
    # Bulk operations
    path('bulk/import/', views.BulkImportView.as_view(), name='bulk-import'),
    path('bulk/update/', views.BulkUpdateView.as_view(), name='bulk-update'),
    path('bulk/delete/', views.BulkDeleteView.as_view(), name='bulk-delete'),
    
    # Data synchronization
    path('sync/status/', views.SyncStatusView.as_view(), name='sync-status'),
    path('sync/trigger/', views.TriggerSyncView.as_view(), name='trigger-sync'),
] 