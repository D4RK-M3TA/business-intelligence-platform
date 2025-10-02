"""
URL patterns for database monitoring and management
"""

from django.urls import path
from . import views

app_name = 'database'

urlpatterns = [
    # Dashboard views
    path('dashboard/', views.database_dashboard, name='dashboard'),
    path('public/', views.public_dashboard, name='public_dashboard'),
    
    # Table viewer
    path('table/<str:table_name>/', views.table_viewer, name='table_viewer'),
    
    # API endpoints
    path('api/status/', views.database_status_api, name='status_api'),
    path('api/table/<str:table_name>/', views.table_details_api, name='table_details_api'),
    path('api/table/<str:table_name>/data/', views.table_data_api, name='table_data_api'),
    path('api/migrations/', views.migration_history_api, name='migration_history_api'),
    path('api/search/', views.search_tables_api, name='search_tables_api'),
]
