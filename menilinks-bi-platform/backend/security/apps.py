"""
Security App Configuration
"""

from django.apps import AppConfig


class SecurityConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'security'
    verbose_name = 'Security & Compliance'
    
    def ready(self):
        """
        Initialize security components when app is ready
        """
        import security.signals  # Import signals







































