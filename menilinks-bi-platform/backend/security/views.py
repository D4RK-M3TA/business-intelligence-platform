"""
Security Views for Menilinks BI Platform
Enhanced authentication, authorization, and security monitoring
"""

import logging
from datetime import datetime, timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.cache import cache
from django.db.models import Q
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from .authentication import JWTTokenManager
from .audit import AuditLogger
from .models import SecurityEvent, UserSession, DataAccessLog, SecurityPolicy
from .validation import SecurityValidator, DataQualityValidator
from .encryption import DataMasking
import json

logger = logging.getLogger(__name__)


class EnhancedLoginView(APIView):
    """
    Enhanced login view with security features
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        """
        Enhanced login with security monitoring
        """
        username_or_email = request.data.get('username')
        password = request.data.get('password')
        two_factor_code = request.data.get('two_factor_code')
        remember_me = request.data.get('remember_me', False)
        
        # Security validation
        try:
            SecurityValidator.validate_no_sql_injection(username_or_email)
            SecurityValidator.validate_no_xss(username_or_email)
        except Exception as e:
            AuditLogger.log_security_incident(
                'suspicious_activity',
                f'Invalid input in login attempt: {str(e)}',
                request=request,
                severity='medium'
            )
            return Response({'error': 'Invalid input'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check rate limiting
        client_ip = self._get_client_ip(request)
        if self._is_rate_limited(client_ip):
            AuditLogger.log_security_incident(
                'rate_limit_exceeded',
                f'Login rate limit exceeded for IP: {client_ip}',
                request=request,
                severity='high'
            )
            return Response({'error': 'Too many login attempts'}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        
        # Authenticate user
        user = authenticate(username=username_or_email, password=password)
        
        if not user:
            # Try email authentication
            if '@' in username_or_email:
                try:
                    user_obj = User.objects.get(email=username_or_email)
                    user = authenticate(username=user_obj.username, password=password)
                except User.DoesNotExist:
                    user = None
        
        if user:
            # Check if user is active
            if not user.is_active:
                AuditLogger.log_security_incident(
                    'unauthorized_access',
                    f'Login attempt with inactive account: {user.username}',
                    request=request,
                    user=user,
                    severity='medium'
                )
                return Response({'error': 'Account is disabled'}, status=status.HTTP_403_FORBIDDEN)
            
            # Check for 2FA requirement
            from mfa.models import MFASettings
            try:
                # Use cache to reduce database queries
                cache_key = f"mfa_settings_{user.id}"
                mfa_settings = cache.get(cache_key)
                
                if not mfa_settings:
                    mfa_settings = MFASettings.objects.get(user=user)
                    # Cache for 5 minutes
                    cache.set(cache_key, mfa_settings, 300)
                
                if mfa_settings.is_enabled and not user.is_superuser:
                    if not two_factor_code:
                        return Response({
                            'error': 'Two-factor authentication required',
                            'requires_2fa': True,
                            'email': user.email
                        }, status=status.HTTP_401_UNAUTHORIZED)
                    
                    # Verify 2FA code
                    if not (mfa_settings.email_otp and 
                           mfa_settings.email_otp == two_factor_code and 
                           mfa_settings.email_otp_expiry and 
                           mfa_settings.email_otp_expiry > timezone.now()):
                        AuditLogger.log_security_incident(
                            'failed_login',
                            f'Invalid 2FA code for user: {user.username}',
                            request=request,
                            user=user,
                            severity='medium'
                        )
                        return Response({'error': 'Invalid or expired 2FA code'}, 
                                      status=status.HTTP_400_BAD_REQUEST)
                    
                    # Clear used OTP
                    mfa_settings.email_otp = ''
                    mfa_settings.save()
                    # Invalidate cache after clearing OTP
                    cache.delete(cache_key)
            except MFASettings.DoesNotExist:
                # No 2FA settings found - this is a security issue
                # For non-superusers, 2FA is mandatory
                if not user.is_superuser:
                    AuditLogger.log_security_incident(
                        'security_violation',
                        f'Login attempt without 2FA configuration for user: {user.username}',
                        request=request,
                        user=user,
                        severity='high'
                    )
                    return Response({
                        'error': 'Two-factor authentication is required but not configured. Please contact administrator.',
                        'requires_2fa': True,
                        'email': user.email
                    }, status=status.HTTP_401_UNAUTHORIZED)
                # Superusers can proceed without 2FA settings
            
            # Successful login
            login(request, user)
            
            # Create session
            session = self._create_user_session(request, user, remember_me)
            
            # Generate JWT token
            token_expiry = 24 * 7 if remember_me else 24  # 7 days or 1 day
            jwt_token = JWTTokenManager.generate_token(user, token_expiry)
            
            # Create or get API token
            token, created = Token.objects.get_or_create(user=user)
            
            # Log successful login
            AuditLogger.log_event(
                'login_success',
                'User logged in successfully',
                user=user,
                request=request,
                risk_level='low',
                additional_data={
                    'remember_me': remember_me,
                    'session_id': session.session_key if session else None
                }
            )
            
            return Response({
                'token': token.key,
                'jwt_token': jwt_token,
                'user': {
                    'id': user.pk,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser,
                    'is_two_factor_enabled': getattr(mfa_settings, 'is_enabled', False) if 'mfa_settings' in locals() else False,
                },
                'session_id': session.session_key if session else None
            })
        else:
            # Failed login
            AuditLogger.log_security_incident(
                'failed_login',
                f'Failed login attempt for username: {username_or_email}',
                request=request,
                severity='medium'
            )
            
            # Increment failed login count
            self._increment_failed_logins(client_ip)
            
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def _is_rate_limited(self, client_ip):
        """Check if client is rate limited"""
        key = f"login_attempts_{client_ip}"
        attempts = cache.get(key, 0)
        return attempts >= 5  # Max 5 attempts per IP
    
    def _increment_failed_logins(self, client_ip):
        """Increment failed login count"""
        key = f"login_attempts_{client_ip}"
        attempts = cache.get(key, 0) + 1
        cache.set(key, attempts, timeout=900)  # 15 minutes
    
    def _create_user_session(self, request, user, remember_me):
        """Create user session record"""
        try:
            session_key = request.session.session_key
            if not session_key:
                request.session.create()
                session_key = request.session.session_key
            
            # Calculate expiration
            expires_at = timezone.now() + timedelta(days=7 if remember_me else 1)
            
            # Create session record
            session = UserSession.objects.create(
                user=user,
                session_key=session_key,
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                expires_at=expires_at,
                is_secure=request.is_secure(),
                metadata={
                    'remember_me': remember_me,
                    'login_time': timezone.now().isoformat()
                }
            )
            
            return session
        except Exception as e:
            logger.error(f"Failed to create user session: {e}")
            return None


class LogoutView(APIView):
    """
    Enhanced logout view
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Logout user and invalidate sessions
        """
        user = request.user
        
        # Log logout event
        AuditLogger.log_event(
            'logout',
            'User logged out',
            user=user,
            request=request,
            risk_level='low'
        )
        
        # Invalidate JWT token
        jwt_token = request.META.get('HTTP_AUTHORIZATION', '').replace('Bearer ', '')
        if jwt_token:
            JWTTokenManager.blacklist_token(jwt_token)
        
        # Terminate user session
        session_key = request.session.session_key
        if session_key:
            try:
                UserSession.objects.filter(session_key=session_key).update(
                    status='terminated'
                )
            except Exception as e:
                logger.error(f"Failed to terminate session: {e}")
        
        # Logout user
        logout(request)
        
        return Response({'message': 'Logged out successfully'})


class SecurityDashboardView(APIView):
    """
    Security dashboard data
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        """
        Get security dashboard data
        """
        if not request.user.is_staff:
            return Response({'error': 'Insufficient permissions'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get recent security events
        recent_events = SecurityEvent.objects.filter(
            timestamp__gte=timezone.now() - timedelta(days=7)
        ).order_by('-timestamp')[:10]
        
        # Get active sessions
        active_sessions = UserSession.objects.filter(
            status='active',
            expires_at__gt=timezone.now()
        ).count()
        
        # Get failed login attempts
        failed_logins = SecurityEvent.objects.filter(
            event_type='login_failed',
            timestamp__gte=timezone.now() - timedelta(days=1)
        ).count()
        
        # Get data access summary
        data_access = DataAccessLog.objects.filter(
            timestamp__gte=timezone.now() - timedelta(days=1)
        ).values('resource_type').annotate(
            count=models.Count('id')
        ).order_by('-count')[:5]
        
        return Response({
            'recent_events': [
                {
                    'id': str(event.id),
                    'type': event.event_type,
                    'severity': event.severity,
                    'description': event.description,
                    'timestamp': event.timestamp.isoformat(),
                    'user': event.user.username if event.user else 'Anonymous'
                }
                for event in recent_events
            ],
            'statistics': {
                'active_sessions': active_sessions,
                'failed_logins_24h': failed_logins,
                'total_events_7d': recent_events.count()
            },
            'data_access_summary': list(data_access)
        })


class DataAccessLogView(APIView):
    """
    Data access logging endpoint
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """
        Log data access event
        """
        data = request.data
        
        # Validate required fields
        required_fields = ['access_type', 'resource_type', 'resource_name']
        for field in required_fields:
            if field not in data:
                return Response({'error': f'Missing required field: {field}'}, 
                              status=status.HTTP_400_BAD_REQUEST)
        
        # Create data access log
        try:
            access_log = DataAccessLog.objects.create(
                user=request.user,
                access_type=data['access_type'],
                resource_type=data['resource_type'],
                resource_id=data.get('resource_id', ''),
                resource_name=data['resource_name'],
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                request_path=request.path,
                request_method=request.method,
                data_sensitivity=data.get('data_sensitivity', 'internal'),
                compliance_tags=data.get('compliance_tags', []),
                additional_data=data.get('additional_data', {})
            )
            
            # Log audit event
            AuditLogger.log_event(
                'data_access',
                f"Accessed {data['resource_type']}: {data['resource_name']}",
                user=request.user,
                request=request,
                resource=data['resource_name'],
                risk_level='low'
            )
            
            return Response({'message': 'Access logged successfully'})
            
        except Exception as e:
            logger.error(f"Failed to log data access: {e}")
            return Response({'error': 'Failed to log access'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def security_health_check(request):
    """
    Security system health check
    """
    if not request.user.is_staff:
        return Response({'error': 'Insufficient permissions'}, status=status.HTTP_403_FORBIDDEN)
    
    # Check various security components
    health_status = {
        'timestamp': timezone.now().isoformat(),
        'status': 'healthy',
        'components': {}
    }
    
    # Check database connectivity
    try:
        SecurityEvent.objects.count()
        health_status['components']['database'] = 'healthy'
    except Exception as e:
        health_status['components']['database'] = f'unhealthy: {str(e)}'
        health_status['status'] = 'unhealthy'
    
    # Check cache connectivity
    try:
        cache.set('health_check', 'test', timeout=10)
        cache.get('health_check')
        health_status['components']['cache'] = 'healthy'
    except Exception as e:
        health_status['components']['cache'] = f'unhealthy: {str(e)}'
        health_status['status'] = 'unhealthy'
    
    # Check recent security events
    try:
        recent_events = SecurityEvent.objects.filter(
            timestamp__gte=timezone.now() - timedelta(hours=1)
        ).count()
        health_status['components']['security_events'] = f'healthy ({recent_events} events)'
    except Exception as e:
        health_status['components']['security_events'] = f'unhealthy: {str(e)}'
        health_status['status'] = 'unhealthy'
    
    return Response(health_status)
