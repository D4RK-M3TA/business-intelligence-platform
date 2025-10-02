from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'orders', views.OrderViewSet)
router.register(r'invoices', views.InvoiceViewSet)
router.register(r'quotations', views.QuotationViewSet)
router.register(r'opportunities', views.OpportunityViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # Sales management endpoints
    path('orders/<uuid:pk>/status/', views.OrderStatusView.as_view(), name='order-status'),
    path('orders/<uuid:pk>/tracking/', views.OrderTrackingView.as_view(), name='order-tracking'),
    path('orders/<uuid:pk>/approval/', views.OrderApprovalView.as_view(), name='order-approval'),
    
    # Invoice management endpoints
    path('invoices/<uuid:pk>/payment/', views.InvoicePaymentView.as_view(), name='invoice-payment'),
    path('invoices/<uuid:pk>/reminder/', views.InvoiceReminderView.as_view(), name='invoice-reminder'),
    path('invoices/<uuid:pk>/pdf/', views.InvoicePDFView.as_view(), name='invoice-pdf'),
    
    # Quotation management endpoints
    path('quotations/<uuid:pk>/convert/', views.ConvertQuotationView.as_view(), name='convert-quotation'),
    path('quotations/<uuid:pk>/expire/', views.ExpireQuotationView.as_view(), name='expire-quotation'),
    path('quotations/<uuid:pk>/pdf/', views.QuotationPDFView.as_view(), name='quotation-pdf'),
    
    # Opportunity management endpoints
    path('opportunities/<uuid:pk>/pipeline/', views.OpportunityPipelineView.as_view(), name='opportunity-pipeline'),
    path('opportunities/<uuid:pk>/probability/', views.OpportunityProbabilityView.as_view(), name='opportunity-probability'),
    path('opportunities/<uuid:pk>/activities/', views.OpportunityActivitiesView.as_view(), name='opportunity-activities'),
    
    # Sales analytics endpoints
    path('analytics/revenue/', views.RevenueAnalyticsView.as_view(), name='revenue-analytics'),
    path('analytics/forecast/', views.SalesForecastView.as_view(), name='sales-forecast'),
    path('analytics/performance/', views.SalesPerformanceView.as_view(), name='sales-performance'),
    path('analytics/pipeline/', views.SalesPipelineView.as_view(), name='sales-pipeline'),
    
    # Sales reporting endpoints
    path('reports/daily/', views.DailySalesReportView.as_view(), name='daily-sales-report'),
    path('reports/monthly/', views.MonthlySalesReportView.as_view(), name='monthly-sales-report'),
    path('reports/quarterly/', views.QuarterlySalesReportView.as_view(), name='quarterly-sales-report'),
    path('reports/yearly/', views.YearlySalesReportView.as_view(), name='yearly-sales-report'),
    
    # Sales team management
    path('team/performance/', views.TeamPerformanceView.as_view(), name='team-performance'),
    path('team/targets/', views.TeamTargetsView.as_view(), name='team-targets'),
    path('team/commissions/', views.TeamCommissionsView.as_view(), name='team-commissions'),
    
    # Sales automation
    path('automation/workflows/', views.SalesWorkflowsView.as_view(), name='sales-workflows'),
    path('automation/triggers/', views.SalesTriggersView.as_view(), name='sales-triggers'),
    path('automation/templates/', views.SalesTemplatesView.as_view(), name='sales-templates'),
] 