from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'customers', views.CustomerViewSet)
router.register(r'contacts', views.ContactViewSet)
router.register(r'contracts', views.ContractViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # Customer management endpoints
    path('customers/<uuid:pk>/profile/', views.CustomerProfileView.as_view(), name='customer-profile'),
    path('customers/<uuid:pk>/history/', views.CustomerHistoryView.as_view(), name='customer-history'),
    path('customers/<uuid:pk>/analytics/', views.CustomerAnalyticsView.as_view(), name='customer-analytics'),
    
    # Contact management endpoints
    path('contacts/<uuid:pk>/communications/', views.ContactCommunicationsView.as_view(), name='contact-communications'),
    path('contacts/<uuid:pk>/preferences/', views.ContactPreferencesView.as_view(), name='contact-preferences'),
    
    # Contract management endpoints
    path('contracts/<uuid:pk>/terms/', views.ContractTermsView.as_view(), name='contract-terms'),
    path('contracts/<uuid:pk>/renewal/', views.ContractRenewalView.as_view(), name='contract-renewal'),
    path('contracts/<uuid:pk>/performance/', views.ContractPerformanceView.as_view(), name='contract-performance'),
    
    # Customer analytics endpoints
    path('analytics/summary/', views.CustomerSummaryView.as_view(), name='customer-summary'),
    path('analytics/segmentation/', views.CustomerSegmentationView.as_view(), name='customer-segmentation'),
    path('analytics/lifetime-value/', views.CustomerLifetimeValueView.as_view(), name='customer-lifetime-value'),
    
    # Customer import/export
    path('import/csv/', views.ImportCustomersView.as_view(), name='import-customers'),
    path('export/csv/', views.ExportCustomersView.as_view(), name='export-customers'),
    
    # Customer search and filtering
    path('search/', views.CustomerSearchView.as_view(), name='customer-search'),
    path('filter/', views.CustomerFilterView.as_view(), name='customer-filter'),
] 