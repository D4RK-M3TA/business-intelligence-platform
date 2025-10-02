"""
Security Signals for Menilinks BI Platform
Automatic security event logging
"""

from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from .models import SecurityEvent, DataAccessLog
try:
    from .audit import AuditLogger
except ImportError:
    # Skip audit logging if audit module is not available yet
    AuditLogger = None
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    """
    Log successful user login
    """
    if AuditLogger is None:
        return
    
    try:
        AuditLogger.log_event(
            'login_success',
            'User logged in successfully',
            user=user,
            request=request,
            risk_level='low'
        )
    except Exception as e:
        logger.error(f"Failed to log login event: {e}")


@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    """
    Log user logout
    """
    if AuditLogger is None:
        return
    
    try:
        AuditLogger.log_event(
            'logout',
            'User logged out',
            user=user,
            request=request,
            risk_level='low'
        )
    except Exception as e:
        logger.error(f"Failed to log logout event: {e}")


@receiver(user_login_failed)
def log_login_failed(sender, credentials, request, **kwargs):
    """
    Log failed login attempt
    """
    if AuditLogger is None:
        return
    
    try:
        username = credentials.get('username', 'Unknown')
        AuditLogger.log_security_incident(
            'failed_login',
            f'Failed login attempt for username: {username}',
            request=request,
            severity='medium'
        )
    except Exception as e:
        logger.error(f"Failed to log failed login event: {e}")


@receiver(post_save, sender=User)
def log_user_creation(sender, instance, created, **kwargs):
    """
    Log user creation
    """
    if AuditLogger is None or not created:
        return
    
    try:
        AuditLogger.log_event(
            'user_created',
            f'New user created: {instance.username}',
            user=instance,
            risk_level='low'
        )
    except Exception as e:
        logger.error(f"Failed to log user creation event: {e}")


@receiver(pre_save, sender=User)
def log_user_modification(sender, instance, **kwargs):
    """
    Log user modifications
    """
    if AuditLogger is None or not instance.pk:
        return
    
    try:
        old_instance = User.objects.get(pk=instance.pk)
        changes = []
        
        if old_instance.is_active != instance.is_active:
            changes.append(f"Active status: {old_instance.is_active} -> {instance.is_active}")
        
        if old_instance.is_staff != instance.is_staff:
            changes.append(f"Staff status: {old_instance.is_staff} -> {instance.is_staff}")
        
        if old_instance.is_superuser != instance.is_superuser:
            changes.append(f"Superuser status: {old_instance.is_superuser} -> {instance.is_superuser}")
        
        if changes:
            AuditLogger.log_event(
                'user_modified',
                f'User modified: {", ".join(changes)}',
                user=instance,
                risk_level='medium',
                additional_data={'changes': changes}
            )
    except User.DoesNotExist:
        pass
    except Exception as e:
        logger.error(f"Failed to log user modification event: {e}")
