"""
URL configuration for menilinks_bi project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from django.http import JsonResponse, HttpResponse
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

# Brand the Django admin
admin.site.site_header = "Menilinks Mining BI Administration"
admin.site.site_title = "Menilinks Mining BI Admin"
admin.site.index_title = "Welcome to Menilinks Mining BI Administration"

def api_root(request):
    """API root endpoint"""
    return JsonResponse({
        'message': 'Menilinks BI Platform API',
        'version': '1.0.0',
        'endpoints': {
            'auth': '/api/v1/auth/',
            'dashboard': '/api/v1/dashboard/',
            'analytics': '/api/v1/analytics/',
            'ml': '/api/v1/ml/',
            'reports': '/api/v1/reports/',
            'alerts': '/api/v1/alerts/',
            'chatbot': '/api/v1/chatbot/',
            'mfa': '/api/v1/mfa/',
        }
    })

urlpatterns = [
    # Root redirect to admin
    path('', lambda request: redirect('admin:index'), name='root'),
    
    # Favicon
    path('favicon.ico', RedirectView.as_view(url='/static/favicon.ico', permanent=True), name='favicon'),
    
    # Redirect accounts login to auth login
    path('accounts/login/', lambda request: redirect('/api/v1/auth/login/'), name='accounts_login'),
    
    # Simple redirect to database dashboard
    path('db/', lambda request: redirect('/api/v1/database/public/'), name='db_dashboard'),
    
    # Admin interface
    path('admin/', admin.site.urls),
    
    # API documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # API endpoints
    path('api/v1/', include([
        # API root
        path('', api_root, name='api_root'),
        
        # Authentication
        path('auth/', include('accounts.urls')),
        
        # Data ingestion
        path('data/', include('data_ingestion.urls')),
        
        # Analytics and KPIs
        path('analytics/', include('analytics.urls')),
        
        # Reporting
        path('reports/', include('reporting.urls')),
        
        # Alerts
        path('alerts/', include('alerts.urls')),
        
        # Chatbot
        path('chatbot/', include('chatbot.urls')),
        
        # Scenarios
        path('scenarios/', include('scenarios.urls')),
        
        # Machine Learning
        path('ml/', include('ml.urls')),
        path('ml_models/', include('ml_models.urls')),
        
        # Churn Prediction
        path('churn/', include('churn_prediction.urls')),
        
        # Dashboard
        path('dashboard/', include('dashboard.urls')),
        
        # Customers
        path('customers/', include('customers.urls')),
        
        # Sales
        path('sales/', include('sales.urls')),
        
        # Projects
        path('projects/', include('projects.urls')),
        
        # MFA
        path('mfa/', include('mfa.urls')),
        
        # Database monitoring
        path('database/', include('database.urls')),
        
    ])),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)