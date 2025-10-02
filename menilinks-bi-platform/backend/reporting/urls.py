"""
URL patterns for reporting API
"""
from django.urls import path
from . import api_views

app_name = 'reporting'

urlpatterns = [
    # Report management
    path('reports/', api_views.get_reports, name='get_reports'),
    path('reports/generate/', api_views.generate_report, name='generate_report'),
    path('reports/<uuid:report_id>/', api_views.get_report_details, name='get_report_details'),
    path('reports/<uuid:report_id>/download/<str:format_type>/', api_views.download_report, name='download_report'),
    path('reports/<uuid:report_id>/delete/', api_views.delete_report, name='delete_report'),
    
    # Templates and scheduling
    path('templates/', api_views.get_report_templates, name='get_report_templates'),
    path('scheduled/', api_views.get_scheduled_reports, name='get_scheduled_reports'),
    path('schedule/', api_views.schedule_report, name='schedule_report'),
    
    # Analytics
    path('analytics/', api_views.get_report_analytics, name='get_report_analytics'),
]