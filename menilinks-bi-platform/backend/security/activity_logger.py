"""
User Activity Logging Service
Automatically tracks user activities across the platform
"""

import logging
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from django.db import transaction
from .models import UserLoginLog, UserAccessLog, UserActivity, AdminActivityLog
import json

logger = logging.getLogger(__name__)
User = get_user_model()


class ActivityLogger:
    """
    Centralized activity logging service
    """
    
    @staticmethod
    def log_login(user, request, status='success', failure_reason=''):
        """
        Log user login activity
        """
        try:
            with transaction.atomic():
                # Ensure we always have a non-empty session key value
                safe_session_key = ''
                try:
                    safe_session_key = request.session.session_key if hasattr(request, 'session') and request.session.session_key else 'anonymous'
                except Exception:
                    safe_session_key = 'anonymous'

                login_log = UserLoginLog.objects.create(
                    user=user if status == 'success' else None,
                    username=user.username if user else request.data.get('username', 'unknown'),
                    ip_address=ActivityLogger._get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    status=status,
                    session_key=safe_session_key,
                    failure_reason=failure_reason,
                    device_info=ActivityLogger._get_device_info(request)
                )
                
                # Also log as general activity
                if user and status == 'success':
                    ActivityLogger.log_activity(
                        user=user,
                        activity_type='login',
                        description=f'User logged in successfully',
                        request=request
                    )
                
                return login_log
        except Exception as e:
            logger.error(f"Failed to log login activity: {e}")
            return None
    
    @staticmethod
    def log_logout(user, request):
        """
        Log user logout activity
        """
        try:
            with transaction.atomic():
                # Update the most recent login log for this user
                recent_login = UserLoginLog.objects.filter(
                    user=user,
                    session_key=request.session.session_key,
                    logout_time__isnull=True
                ).first()
                
                if recent_login:
                    recent_login.logout_time = timezone.now()
                    recent_login.save()
                
                # Log as general activity
                ActivityLogger.log_activity(
                    user=user,
                    activity_type='logout',
                    description='User logged out',
                    request=request
                )
                
        except Exception as e:
            logger.error(f"Failed to log logout activity: {e}")
    
    @staticmethod
    def log_access(user, request, access_type='page_view', resource='', resource_type='', 
                   status_code=None, duration=None, data_size=None, additional_data=None):
        """
        Log user access to resources
        """
        try:
            with transaction.atomic():
                access_log = UserAccessLog.objects.create(
                    user=user,
                    access_type=access_type,
                    resource=resource or request.path,
                    resource_type=resource_type,
                    method=request.method,
                    status_code=status_code,
                    ip_address=ActivityLogger._get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    duration=duration,
                    data_size=data_size,
                    additional_data=additional_data or {}
                )
                
                return access_log
        except Exception as e:
            logger.error(f"Failed to log access activity: {e}")
            return None
    
    @staticmethod
    def log_activity(user, activity_type, description, request=None, resource='', metadata=None):
        """
        Log general user activity
        """
        try:
            with transaction.atomic():
                # Ensure non-empty session id
                safe_session_id = ''
                try:
                    safe_session_id = request.session.session_key if request and hasattr(request, 'session') and request.session.session_key else 'anonymous'
                except Exception:
                    safe_session_id = 'anonymous'

                activity = UserActivity.objects.create(
                    user=user,
                    activity_type=activity_type,
                    description=description,
                    resource=resource,
                    ip_address=ActivityLogger._get_client_ip(request) if request else '127.0.0.1',
                    user_agent=request.META.get('HTTP_USER_AGENT', '') if request else '',
                    session_id=safe_session_id,
                    metadata=metadata or {}
                )
                
                return activity
        except Exception as e:
            logger.error(f"Failed to log user activity: {e}")
            return None
    
    @staticmethod
    def log_admin_activity(admin_user, action_type, action_description, request=None, 
                          target_user=None, resource_affected='', old_values=None, new_values=None):
        """
        Log admin activities
        """
        try:
            with transaction.atomic():
                # Ensure non-empty session id
                safe_session_id = ''
                try:
                    safe_session_id = request.session.session_key if request and hasattr(request, 'session') and request.session.session_key else 'anonymous'
                except Exception:
                    safe_session_id = 'anonymous'

                admin_log = AdminActivityLog.objects.create(
                    admin_user=admin_user,
                    action_type=action_type,
                    action_description=action_description,
                    target_user=target_user,
                    resource_affected=resource_affected,
                    old_values=old_values or {},
                    new_values=new_values or {},
                    ip_address=ActivityLogger._get_client_ip(request) if request else '127.0.0.1',
                    user_agent=request.META.get('HTTP_USER_AGENT', '') if request else '',
                    session_id=safe_session_id
                )
                
                return admin_log
        except Exception as e:
            logger.error(f"Failed to log admin activity: {e}")
            return None
    
    @staticmethod
    def _get_client_ip(request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        return ip
    
    @staticmethod
    def _get_device_info(request):
        """Extract device and browser information"""
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Simple device detection
        device_info = {
            'user_agent': user_agent,
            'is_mobile': any(mobile in user_agent.lower() for mobile in ['mobile', 'android', 'iphone']),
            'is_tablet': any(tablet in user_agent.lower() for tablet in ['tablet', 'ipad']),
        }
        
        # Browser detection
        if 'chrome' in user_agent.lower():
            device_info['browser'] = 'Chrome'
        elif 'firefox' in user_agent.lower():
            device_info['browser'] = 'Firefox'
        elif 'safari' in user_agent.lower():
            device_info['browser'] = 'Safari'
        elif 'edge' in user_agent.lower():
            device_info['browser'] = 'Edge'
        else:
            device_info['browser'] = 'Unknown'
        
        return device_info


# Django signal handlers for automatic logging
@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    """Automatically log user login"""
    ActivityLogger.log_login(user, request, status='success')


@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    """Automatically log user logout"""
    ActivityLogger.log_logout(user, request)


# Middleware to automatically log page views and API calls
class ActivityLoggingMiddleware:
    """
    Middleware to automatically log user activities
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Skip logging for static files, admin, and certain paths
        if self._should_skip_logging(request.path):
            return self.get_response(request)
        
        # Start timing
        import time
        start_time = time.time()
        
        # Process request
        response = self.get_response(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Log activity if user is authenticated
        if hasattr(request, 'user') and request.user.is_authenticated:
            self._log_request_activity(request, response, duration)
        
        return response
    
    def _should_skip_logging(self, path):
        """Determine if we should skip logging for this path"""
        skip_patterns = [
            '/static/',
            '/media/',
            '/admin/jsi18n/',
            '/admin/static/',
            '/favicon.ico',
            '/api/v1/auth/auth/login/',  # Skip login endpoint to avoid duplicate logging
        ]
        return any(path.startswith(pattern) for pattern in skip_patterns)
    
    def _log_request_activity(self, request, response, duration):
        """Log the request activity"""
        try:
            # Determine access type
            if request.path.startswith('/api/'):
                access_type = 'api_call'
                resource_type = 'API'
            elif request.path.startswith('/admin/'):
                access_type = 'admin_action'
                resource_type = 'Admin'
            else:
                access_type = 'page_view'
                resource_type = 'Page'
            
            # Log the access
            ActivityLogger.log_access(
                user=request.user,
                request=request,
                access_type=access_type,
                resource=request.path,
                resource_type=resource_type,
                status_code=response.status_code,
                duration=duration,
                data_size=len(response.content) if hasattr(response, 'content') else None,
                additional_data={
                    'query_params': dict(request.GET),
                    'content_type': response.get('Content-Type', ''),
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to log request activity: {e}")


















