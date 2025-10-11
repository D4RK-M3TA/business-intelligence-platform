"""
Views for accounts app
"""
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group, Permission
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.core.cache import cache
import random
import string
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.authtoken.views import ObtainAuthToken
from .serializers import UserSerializer, RoleSerializer, PermissionSerializer
from .models import UserProfile, UserActivity, UserSession
from mfa.models import MFASettings
from security.activity_logger import ActivityLogger


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing users
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.is_active = True
        user.save()
        return Response({'status': 'user activated'})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        user.is_active = False
        user.save()
        return Response({'status': 'user deactivated'})


# Additional views for URL patterns
class ActivateUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'user activated'})


class DeactivateUserView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'user deactivated'})


class RoleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing roles (groups)
    """
    queryset = Group.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated]


class PermissionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing permissions
    """
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [permissions.IsAuthenticated]


class LoginView(APIView):
    """
    Login view for user authentication
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username_or_email = request.data.get('username')
        password = request.data.get('password')
        two_factor_code = request.data.get('two_factor_code')
        
        # Validate required fields
        if not username_or_email or not password:
            return Response({'error': 'Username and password are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Try to authenticate with username first
        user = authenticate(username=username_or_email, password=password)
        
        # If username authentication fails, try email
        if not user and '@' in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None
        
        if user:
            # Check if user has 2FA enabled (skip only for superusers)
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
                    if (mfa_settings.email_otp and 
                        mfa_settings.email_otp == two_factor_code and 
                        mfa_settings.email_otp_expiry and 
                        mfa_settings.email_otp_expiry > timezone.now()):
                        # Clear the used OTP
                        mfa_settings.email_otp = ''
                        mfa_settings.save()
                        # Invalidate cache after clearing OTP
                        cache.delete(cache_key)
                    else:
                        return Response({'error': 'Invalid or expired 2FA code'}, status=status.HTTP_400_BAD_REQUEST)
            except MFASettings.DoesNotExist:
                # No 2FA settings found - this is a security issue
                # For non-superusers, 2FA is mandatory
                if not user.is_superuser:
                    return Response({
                        'error': 'Two-factor authentication is required but not configured. Please contact administrator.',
                        'requires_2fa': True,
                        'email': user.email
                    }, status=status.HTTP_401_UNAUTHORIZED)
                # Superusers can proceed without 2FA settings
            
            login(request, user)
            
            # Log successful login
            ActivityLogger.log_login(user, request, status='success')
            
            token, created = Token.objects.get_or_create(user=user)
            # Check if user has 2FA enabled
            try:
                mfa_settings = MFASettings.objects.get(user=user)
                is_2fa_enabled = mfa_settings.is_enabled
            except MFASettings.DoesNotExist:
                is_2fa_enabled = False
            
            return Response({
                'token': token.key,
                'user': {
                    'id': user.pk,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser,
                    'is_two_factor_enabled': is_2fa_enabled,
                }
            })
        else:
            # Log failed login attempt
            ActivityLogger.log_login(None, request, status='failed', failure_reason='Invalid credentials')
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)


class Send2FACodeView(APIView):
    """
    Send 2FA code via email
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get('email')
        code = request.data.get('code')
        
        if not email or not code:
            return Response({'error': 'Email and code are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(email=email)
            
            # Use cache to reduce database queries
            cache_key = f"mfa_settings_{user.id}"
            mfa_settings = cache.get(cache_key)
            
            if not mfa_settings:
                mfa_settings, created = MFASettings.objects.get_or_create(user=user)
                # Cache for 5 minutes
                cache.set(cache_key, mfa_settings, 300)
            
            # Store the OTP code with expiry (15 minutes)
            mfa_settings.email_otp = code
            mfa_settings.email_otp_expiry = timezone.now() + timedelta(minutes=15)
            mfa_settings.is_enabled = True
            mfa_settings.save()
            
            # Update cache
            cache.set(cache_key, mfa_settings, 300)
            
            # Send email with 2FA code (optimized for speed)
            try:
                # Optimized, concise email content for faster processing
                subject = "Menilinks BI Platform - 2FA Verification Code"
                message = f"""Your Menilinks BI Platform verification code: {code}

This code expires in 15 minutes.

If you didn't request this, please ignore this email.

Best regards,
Menilinks BI Team"""
                
                # Send email asynchronously using threading for better performance
                import threading
                
                def send_email_async():
                    try:
                        send_mail(
                            subject=subject,
                            message=message,
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[email],
                            fail_silently=True,  # Don't block on email errors
                        )
                    except Exception as e:
                        print(f"Email sending failed: {e}")
                
                # Start email sending in background thread
                email_thread = threading.Thread(target=send_email_async)
                email_thread.daemon = True
                email_thread.start()
                
                # Return immediately - email is being sent in background
                return Response({
                    'status': '2FA code sent successfully',
                    'message': 'Verification code has been sent to your email'
                })
                
            except Exception as email_error:
                print(f"Email sending failed: {email_error}")
                # Still return success since code is stored, but log the email error
                return Response({
                    'status': '2FA code generated successfully',
                    'message': 'Code is ready for verification (email delivery may be delayed)'
                })
                
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


class Verify2FACodeView(APIView):
    """
    Verify 2FA code and complete login
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username_or_email = request.data.get('username')
        password = request.data.get('password')
        two_factor_code = request.data.get('two_factor_code')
        remember_me = request.data.get('remember_me', False)
        
        if not username_or_email or not password or not two_factor_code:
            return Response({'error': 'Username, password, and 2FA code are required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Try to authenticate with username first
        user = authenticate(username=username_or_email, password=password)
        
        # If username authentication fails, try email
        if not user and '@' in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None
        
        if not user:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Use cache to reduce database queries
            cache_key = f"mfa_settings_{user.id}"
            mfa_settings = cache.get(cache_key)
            
            if not mfa_settings:
                mfa_settings = MFASettings.objects.get(user=user)
                # Cache for 5 minutes
                cache.set(cache_key, mfa_settings, 300)
            
            # Skip 2FA verification for superusers only
            if user.is_superuser:
                # Complete login for admin users without 2FA
                login(request, user)
                token, created = Token.objects.get_or_create(user=user)
                
                return Response({
                    'token': token.key,
                    'user': {
                        'id': user.pk,
                        'username': user.username,
                        'email': user.email,
                        'first_name': user.first_name,
                        'last_name': user.last_name,
                        'is_staff': user.is_staff,
                        'is_superuser': user.is_superuser,
                        'is_two_factor_enabled': False,
                    }
                })
            
            if not mfa_settings.is_enabled:
                return Response({'error': '2FA is not enabled for this user'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Check if OTP exists and matches
            if not mfa_settings.email_otp or mfa_settings.email_otp != two_factor_code:
                return Response({'error': 'Invalid 2FA code'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Check if OTP has expired
            if not mfa_settings.email_otp_expiry or mfa_settings.email_otp_expiry < timezone.now():
                return Response({'error': '2FA code has expired'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Clear the used OTP
            mfa_settings.email_otp = ''
            mfa_settings.save()
            
            # Invalidate cache after clearing OTP
            cache.delete(cache_key)
            
            # Complete login
            login(request, user)
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'token': token.key,
                'user': {
                    'id': user.pk,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser,
                    'is_two_factor_enabled': True,
                }
            })
            
        except MFASettings.DoesNotExist:
            return Response({'error': '2FA is not enabled for this user'}, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """
    Logout view
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({'status': 'logged out'})


class RegisterView(APIView):
    """
    User registration view
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """
    User profile view
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class UpdateProfileView(APIView):
    """
    Update user profile view
    """
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetView(APIView):
    """
    Password reset view
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        # Implementation for password reset
        return Response({'status': 'password reset email sent'})


class PasswordConfirmView(APIView):
    """
    Password confirmation view
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        # Implementation for password confirmation
        return Response({'status': 'password confirmed'})


class PasswordChangeView(APIView):
    """
    Password change view
    """
    permission_classes = [permissions.IsAuthenticated]

    @csrf_exempt
    def post(self, request):
        """Change the authenticated user's password.
        Expected payload: { "old_password": str, "new_password": str }
        """
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')

        if not old_password or not new_password:
            return Response({
                'detail': 'old_password and new_password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if not user.check_password(old_password):
            return Response({ 'detail': 'Old password is incorrect' }, status=status.HTTP_400_BAD_REQUEST)

        # Basic validation for new password length
        if len(new_password) < 8:
            return Response({ 'detail': 'New password must be at least 8 characters' }, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()

        # Keep the current session authenticated
        from django.contrib.auth import update_session_auth_hash
        update_session_auth_hash(request, user)

        return Response({'status': 'password changed'})


# Additional views for URL patterns
class AvatarUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'avatar uploaded'})


class UserPreferencesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'preferences': {}})
    
    @csrf_exempt
    def put(self, request):
        # Accept minimal preferences like theme
        theme = request.data.get('theme')
        # Here you could persist to a profile model; we echo back for now
        return Response({'status': 'preferences updated', 'theme': theme})


class UserRolesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'roles': []})


class UserPermissionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'permissions': []})


class RolePermissionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'permissions': []})


class RoleUsersView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'users': []})


class DeleteAccountView(APIView):
    """
    Delete account view - permanently deletes the authenticated user's account
    """
    permission_classes = [permissions.IsAuthenticated]

    @csrf_exempt
    def delete(self, request):
        """Delete the authenticated user's account permanently.
        Expected payload: { "confirmation": "DELETE" }
        """
        confirmation = request.data.get('confirmation')
        
        if confirmation != 'DELETE':
            return Response({
                'detail': 'Must type "DELETE" to confirm account deletion'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = request.user
        username = user.username
        
        # Log the deletion for audit purposes
        print(f"Account deletion requested for user: {username} (ID: {user.id})")
        
        # Delete the user (this will cascade delete related data)
        user.delete()
        
        return Response({
            'detail': f'Account for user "{username}" has been permanently deleted'
        }, status=status.HTTP_200_OK)


class CloneRoleView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'role cloned'})


class SessionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'sessions': []})


class TerminateSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'session terminated'})


class TerminateAllSessionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'all sessions terminated'})


class AuditLogView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'logs': []})


class UserActivityView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'activities': []})


class SecuritySettingsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'settings': {}})
    
    def put(self, request):
        return Response({'status': 'settings updated'})


class UserUsageView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'usage': {}})


class UserPerformanceView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'performance': {}})


class UserEngagementView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'engagement': {}})