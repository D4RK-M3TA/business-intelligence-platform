"""
Celery configuration for menilinks_bi project.
"""
import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')

app = Celery('menilinks_bi')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    'retrain-models-weekly': {
        'task': 'ml_models.tasks.retrain_models',
        'schedule': 604800.0,  # 7 days in seconds
    },
    'generate-daily-reports': {
        'task': 'reports.tasks.generate_daily_reports',
        'schedule': 86400.0,  # 24 hours in seconds
    },
    'check-anomalies-hourly': {
        'task': 'analytics.tasks.detect_anomalies',
        'schedule': 3600.0,  # 1 hour in seconds
    },
    'update-kpis-every-15-minutes': {
        'task': 'dashboard.tasks.update_kpis',
        'schedule': 900.0,  # 15 minutes in seconds
    },
}

app.conf.timezone = 'Africa/Johannesburg'

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')