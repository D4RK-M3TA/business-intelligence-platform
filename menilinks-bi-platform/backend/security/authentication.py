"""
Enhanced Authentication System for Menilinks BI Platform
Implements JWT tokens, session management, and secure authentication
"""

import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.cache import cache
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import BasePermission
import logging

logger = logging.getLogger(__name__)
User = get_user_model()


class JWTAuthentication(BaseAuthentication):
    """
    JWT Token Authentication for API endpoints
    """
    
    def authenticate(self, request):
        """
        Authenticate user using JWT token
        """
        auth_header = request.META.get('HTTP_AUTHORIZATION')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            return None
            
        token = auth_header.split(' ')[1]
        
        try:
            payload = jwt.decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=['HS256']
            )
            
            user_id = payload.get('user_id')
            if not user_id:
                raise AuthenticationFailed('Invalid token')
            
            # Check if token is blacklisted
            if self._is_token_blacklisted(token):
                raise AuthenticationFailed('Token has been revoked')
            
            user = User.objects.get(id=user_id)
            if not user.is_active:
                raise AuthenticationFailed('User account is disabled')
            
            return (user, token)
            
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token')
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found')
    
    def _is_token_blacklisted(self, token):
        """
        Check if token is in blacklist
        """
        return cache.get(f'blacklisted_token_{token}') is not None


class JWTTokenManager:
    """
    JWT Token management utilities
    """
    
    @staticmethod
    def generate_token(user, expires_in_hours=24):
        """
        Generate JWT token for user
        """
        payload = {
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff,
            'is_superuser': user.is_superuser,
            'exp': datetime.utcnow() + timedelta(hours=expires_in_hours),
            'iat': datetime.utcnow(),
            'jti': f"{user.id}_{datetime.utcnow().timestamp()}"
        }
        
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
        
        # Store token in cache for session management
        cache.set(f'user_token_{user.id}', token, timeout=expires_in_hours * 3600)
        
        return token
    
    @staticmethod
    def blacklist_token(token):
        """
        Add token to blacklist
        """
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            exp = payload.get('exp')
            if exp:
                # Calculate remaining time
                remaining_time = datetime.fromtimestamp(exp) - datetime.utcnow()
                if remaining_time.total_seconds() > 0:
                    cache.set(f'blacklisted_token_{token}', True, timeout=int(remaining_time.total_seconds()))
        except jwt.InvalidTokenError:
            pass
    
    @staticmethod
    def refresh_token(user):
        """
        Generate new token and blacklist old one
        """
        old_token = cache.get(f'user_token_{user.id}')
        if old_token:
            JWTTokenManager.blacklist_token(old_token)
        
        return JWTTokenManager.generate_token(user)


class RoleBasedPermission(BasePermission):
    """
    Role-based permission system
    """
    
    def has_permission(self, request, view):
        """
        Check if user has required role/permission
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superuser has all permissions
        if request.user.is_superuser:
            return True
        
        # Check specific permissions based on view
        required_permissions = getattr(view, 'required_permissions', [])
        if not required_permissions:
            return True
        
        # Check if user has any of the required permissions
        user_permissions = request.user.get_all_permissions()
        return any(perm in user_permissions for perm in required_permissions)


class DataAccessPermission(BasePermission):
    """
    Data access permission based on user role and data sensitivity
    """
    
    SENSITIVE_ENDPOINTS = [
        '/api/v1/analytics/financial/',
        '/api/v1/analytics/sales/',
        '/api/v1/ml_models/',
        '/api/v1/reports/',
    ]
    
    def has_permission(self, request, view):
        """
        Check data access permissions
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superuser has full access
        if request.user.is_superuser:
            return True
        
        # Check if endpoint requires special permissions
        path = request.path
        for sensitive_endpoint in self.SENSITIVE_ENDPOINTS:
            if path.startswith(sensitive_endpoint):
                # Require specific permissions for sensitive data
                return request.user.has_perm('analytics.view_financial_data') or \
                       request.user.has_perm('analytics.view_sales_data')
        
        return True


class SessionSecurityMiddleware:
    """
    Enhanced session security middleware
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check for suspicious activity
        if request.user.is_authenticated:
            self._check_session_security(request)
        
        response = self.get_response(request)
        
        # Add security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
        return response
    
    def _check_session_security(self, request):
        """
        Check for suspicious session activity
        """
        user = request.user
        session_key = request.session.session_key
        
        # Check for concurrent sessions
        active_sessions = cache.get(f'user_sessions_{user.id}', [])
        if session_key not in active_sessions:
            active_sessions.append(session_key)
            cache.set(f'user_sessions_{user.id}', active_sessions, timeout=86400)
        
        # Log suspicious activity
        if len(active_sessions) > 3:  # More than 3 concurrent sessions
            logger.warning(f"Multiple concurrent sessions detected for user {user.username}")
        
        # Check for rapid requests (potential DoS)
        request_count = cache.get(f'user_requests_{user.id}_{datetime.now().strftime("%Y%m%d%H%M")}', 0)
        if request_count > 100:  # More than 100 requests per minute
            logger.warning(f"High request rate detected for user {user.username}")
            # Could implement rate limiting here
