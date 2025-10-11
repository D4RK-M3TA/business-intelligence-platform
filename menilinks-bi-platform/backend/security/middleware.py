"""
Security Middleware for Menilinks BI Platform
Implements rate limiting, request logging, and security monitoring
"""

import time
import logging
from django.core.cache import cache
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone
from datetime import datetime, timedelta
import json
import hashlib

logger = logging.getLogger(__name__)


class RateLimitMiddleware(MiddlewareMixin):
    """
    Rate limiting middleware to prevent abuse
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limit_requests = getattr(settings, 'RATE_LIMIT_REQUESTS', 100)
        self.rate_limit_window = getattr(settings, 'RATE_LIMIT_WINDOW', 60)  # seconds
        super().__init__(get_response)
    
    def process_request(self, request):
        """
        Check rate limits before processing request
        """
        # Skip rate limiting for static files and admin
        if request.path.startswith(('/static/', '/media/', '/admin/')):
            return None
        
        # Skip rate limiting for admin users
        if (hasattr(request, 'user') and request.user and 
            not isinstance(request.user, AnonymousUser) and 
            request.user.is_authenticated and 
            (request.user.is_superuser or request.user.username == 'admin')):
            return None
        
        # Get client identifier
        client_id = self._get_client_id(request)
        
        # Check rate limit
        if self._is_rate_limited(client_id):
            logger.warning(f"Rate limit exceeded for client: {client_id}")
            return JsonResponse({
                'error': 'Rate limit exceeded',
                'message': f'Too many requests. Limit: {self.rate_limit_requests} per {self.rate_limit_window} seconds'
            }, status=429)
        
        # Increment request count
        self._increment_request_count(client_id)
        
        return None
    
    def _get_client_id(self, request):
        """
        Get unique client identifier
        """
        # Check if request.user is available (after AuthenticationMiddleware)
        if hasattr(request, 'user') and request.user and not isinstance(request.user, AnonymousUser):
            # Use user ID for authenticated users
            return f"user_{request.user.id}"
        else:
            # Use IP address and user agent for anonymous users or when user is not available yet
            ip = self._get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            return hashlib.md5(f"{ip}_{user_agent}".encode()).hexdigest()
    
    def _get_client_ip(self, request):
        """
        Get client IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def _is_rate_limited(self, client_id):
        """
        Check if client is rate limited
        """
        key = f"rate_limit_{client_id}"
        current_time = int(time.time())
        window_start = current_time - self.rate_limit_window
        
        # Get request timestamps
        request_times = cache.get(key, [])
        
        # Remove old requests outside the window
        request_times = [t for t in request_times if t > window_start]
        
        # Check if limit exceeded
        if len(request_times) >= self.rate_limit_requests:
            return True
        
        return False
    
    def _increment_request_count(self, client_id):
        """
        Increment request count for client
        """
        key = f"rate_limit_{client_id}"
        current_time = int(time.time())
        
        # Get existing request times
        request_times = cache.get(key, [])
        
        # Add current request
        request_times.append(current_time)
        
        # Store updated list
        cache.set(key, request_times, timeout=self.rate_limit_window * 2)


class SecurityLoggingMiddleware(MiddlewareMixin):
    """
    Security-focused request logging middleware
    """
    
    def process_request(self, request):
        """
        Log request details for security monitoring
        """
        # Skip logging for static files
        if request.path.startswith(('/static/', '/media/')):
            return None
        
        # Log suspicious requests
        self._log_suspicious_activity(request)
        
        # Store request start time
        request._security_start_time = time.time()
        
        return None
    
    def process_response(self, request, response):
        """
        Log response details
        """
        # Skip logging for static files
        if request.path.startswith(('/static/', '/media/')):
            return response
        
        # Calculate processing time
        start_time = getattr(request, '_security_start_time', None)
        processing_time = None
        if start_time:
            processing_time = time.time() - start_time
        
        # Log security events
        self._log_security_event(request, response, processing_time)
        
        return response
    
    def _log_suspicious_activity(self, request):
        """
        Detect and log suspicious activity
        """
        suspicious_patterns = [
            r'\.\./',  # Path traversal
            r'<script',  # XSS attempt
            r'union\s+select',  # SQL injection
            r'drop\s+table',  # SQL injection
            r'exec\s*\(',  # Command injection
        ]
        
        import re
        request_data = {
            'path': request.path,
            'method': request.method,
            'query_string': request.META.get('QUERY_STRING', ''),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
        }
        
        # Check for suspicious patterns
        for pattern in suspicious_patterns:
            if re.search(pattern, str(request_data), re.IGNORECASE):
                logger.warning(f"Suspicious activity detected: {pattern} in request from {self._get_client_ip(request)}")
                self._log_security_incident(request, f"Suspicious pattern detected: {pattern}")
                break
    
    def _log_security_event(self, request, response, processing_time):
        """
        Log security events
        """
        # Log failed authentication attempts
        if response.status_code == 401:
            # Check if this is a 2FA required response (expected behavior)
            try:
                response_body = response.content.decode('utf-8')
                if 'Two-factor authentication required' in response_body or 'requires_2fa' in response_body:
                    # This is expected 2FA flow, log as INFO instead of WARNING
                    logger.info(f"2FA required for {request.path} from {self._get_client_ip(request)}")
                else:
                    # Actual authentication failure
                    logger.warning(f"Authentication failed for {request.path} from {self._get_client_ip(request)}")
            except:
                # If we can't read the response, log as warning to be safe
                logger.warning(f"Authentication failed for {request.path} from {self._get_client_ip(request)}")
        
        # Log access to sensitive endpoints
        sensitive_endpoints = [
            '/api/v1/analytics/financial/',
            '/api/v1/analytics/sales/',
            '/api/v1/ml_models/',
            '/api/v1/reports/',
        ]
        
        for endpoint in sensitive_endpoints:
            if request.path.startswith(endpoint):
                username = 'anonymous'
                if hasattr(request, 'user') and request.user and not isinstance(request.user, AnonymousUser):
                    username = request.user.username
                    # Skip logging for admin users to reduce noise
                    if request.user.is_superuser or request.user.username == 'admin':
                        break
                logger.info(f"Access to sensitive endpoint {request.path} by user {username}")
                break
        
        # Log slow requests (potential DoS)
        if processing_time and processing_time > 10:  # More than 10 seconds
            logger.warning(f"Slow request detected: {request.path} took {processing_time:.2f}s")
    
    def _log_security_incident(self, request, incident_type):
        """
        Log security incident
        """
        incident_data = {
            'timestamp': timezone.now().isoformat(),
            'incident_type': incident_type,
            'ip_address': self._get_client_ip(request),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            'path': request.path,
            'method': request.method,
            'user': request.user.username if hasattr(request, 'user') and request.user and not isinstance(request.user, AnonymousUser) else 'anonymous',
            'session_key': request.session.session_key if hasattr(request, 'session') else None,
        }
        
        # Store incident in cache for monitoring
        incidents = cache.get('security_incidents', [])
        incidents.append(incident_data)
        
        # Keep only last 100 incidents
        if len(incidents) > 100:
            incidents = incidents[-100:]
        
        cache.set('security_incidents', incidents, timeout=86400)  # 24 hours
        
        logger.critical(f"Security incident: {incident_type} - {incident_data}")
    
    def _get_client_ip(self, request):
        """
        Get client IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class CSRFProtectionMiddleware(MiddlewareMixin):
    """
    Enhanced CSRF protection middleware
    """
    
    def process_request(self, request):
        """
        Enhanced CSRF protection
        """
        # Skip CSRF for safe methods
        if request.method in ('GET', 'HEAD', 'OPTIONS', 'TRACE'):
            return None
        
        # Skip CSRF for API endpoints with proper authentication
        if request.path.startswith('/api/') and hasattr(request, 'user') and request.user and not isinstance(request.user, AnonymousUser) and request.user.is_authenticated:
            # Check for valid token in header
            token = request.META.get('HTTP_X_CSRF_TOKEN')
            if not token:
                return JsonResponse({'error': 'CSRF token required'}, status=403)
            
            # Validate token
            if not self._validate_csrf_token(request, token):
                return JsonResponse({'error': 'Invalid CSRF token'}, status=403)
        
        return None
    
    def _validate_csrf_token(self, request, token):
        """
        Validate CSRF token
        """
        # This is a simplified validation - in production, use Django's CSRF framework
        session_token = request.session.get('csrf_token')
        return token == session_token


class DataAccessMiddleware(MiddlewareMixin):
    """
    Data access control middleware
    """
    
    def process_request(self, request):
        """
        Check data access permissions
        """
        # Skip for static files, admin, and API endpoints (let REST framework handle auth)
        if request.path.startswith(('/static/', '/media/', '/admin/', '/api/')):
            return None
        
        # Check if user has access to sensitive data
        if self._is_sensitive_endpoint(request.path):
            # Skip security checks for admin users
            if (hasattr(request, 'user') and request.user and 
                not isinstance(request.user, AnonymousUser) and 
                request.user.is_authenticated and 
                (request.user.is_superuser or request.user.username == 'admin')):
                return None  # Admin users are exempt from security checks
            
            # Check if user is available and authenticated
            if not hasattr(request, 'user') or not request.user or isinstance(request.user, AnonymousUser) or not request.user.is_authenticated:
                ip = request.META.get('REMOTE_ADDR', 'unknown')
                logger.warning(f"DataAccessMiddleware: Authentication failed for {request.path} from {ip}")
                return JsonResponse({'error': 'Authentication required'}, status=401)
            
            if not self._has_data_access_permission(request.user, request.path):
                logger.warning(f"DataAccessMiddleware: Unauthorized access to {request.path} by user {request.user.username}")
                return JsonResponse({'error': 'Insufficient permissions'}, status=403)
        
        return None
    
    
    def _is_sensitive_endpoint(self, path):
        """
        Check if endpoint contains sensitive data
        """
        sensitive_patterns = [
            '/api/v1/analytics/financial/',
            '/api/v1/analytics/sales/',
            '/api/v1/ml_models/',
            '/api/v1/reports/',
            '/api/v1/data/sensitive/',
        ]
        
        return any(path.startswith(pattern) for pattern in sensitive_patterns)
    
    def _has_data_access_permission(self, user, path):
        """
        Check if user has permission to access data
        """
        # Superuser and staff have all permissions
        if user.is_superuser or user.is_staff:
            return True
        
        # Check specific permissions based on path
        if '/analytics/financial/' in path:
            return user.has_perm('analytics.view_financial_data')
        elif '/analytics/sales/' in path:
            return user.has_perm('analytics.view_sales_data')
        elif '/ml_models/' in path:
            return user.has_perm('ml_models.view_models')
        elif '/reports/' in path:
            # For reports, allow if user has any reporting permission or is authenticated
            return (user.has_perm('reporting.view_reports') or 
                   user.has_perm('reporting.add_generatedreport') or
                   user.has_perm('reporting.change_generatedreport'))
        
        return True


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Add security headers to responses
    """
    
    def process_response(self, request, response):
        """
        Add security headers
        """
        # Content Security Policy
        response['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self' data:; "
            "connect-src 'self'; "
            "frame-ancestors 'none';"
        )
        
        # Other security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
        
        # HSTS (only for HTTPS)
        if request.is_secure():
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains; preload'
        
        return response
