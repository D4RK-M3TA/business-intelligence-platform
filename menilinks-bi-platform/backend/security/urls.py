"""
Security URLs for Menilinks BI Platform
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'security'

urlpatterns = [
    # Authentication endpoints
    path('auth/login/', views.EnhancedLoginView.as_view(), name='enhanced_login'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    
    # Security monitoring
    path('dashboard/', views.SecurityDashboardView.as_view(), name='security_dashboard'),
    path('health-check/', views.security_health_check, name='security_health_check'),
    
    # Data access logging
    path('data-access/', views.DataAccessLogView.as_view(), name='data_access_log'),
]







































