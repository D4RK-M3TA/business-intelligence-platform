"""
Signals for accounts app
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.contrib.auth.models import User
from .models import UserProfile, UserActivity


@receiver(post_save, sender=User)
def log_user_save(sender, instance, created, **kwargs):
    """Log user creation and updates"""
    if created:
        UserActivity.objects.create(
            user=instance,
            action='create',
            resource='user',
            resource_id=str(instance.id),
            details={'username': instance.username, 'email': instance.email}
        )


@receiver(post_delete, sender=User)
def log_user_delete(sender, instance, **kwargs):
    """Log user deletion"""
    UserActivity.objects.create(
        action='delete',
        resource='user',
        resource_id=str(instance.id),
        details={'username': instance.username, 'email': instance.email}
    )


@receiver(user_login_failed)
def log_failed_login(sender, credentials, request, **kwargs):
    """Log failed login attempts"""
    username = credentials.get('username', 'unknown')
    ip_address = get_client_ip(request) if request else 'unknown'
    user_agent = request.META.get('HTTP_USER_AGENT', '') if request else ''
    
    UserActivity.objects.create(
        action='login_failed',
        resource='authentication',
        ip_address=ip_address,
        user_agent=user_agent,
        details={'username': username}
    )


def get_client_ip(request):
    """Get client IP address from request"""
    if not request:
        return 'unknown'
    
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip