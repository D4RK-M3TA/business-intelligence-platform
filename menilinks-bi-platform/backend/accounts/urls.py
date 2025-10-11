"""
URL configuration for accounts app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'roles', views.RoleViewSet)
router.register(r'permissions', views.PermissionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # Direct login endpoint for frontend compatibility
    path('login/', views.LoginView.as_view(), name='direct-login'),
    
    # Authentication endpoints
    path('auth/login/', views.LoginView.as_view(), name='login'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('auth/register/', views.RegisterView.as_view(), name='register'),
    path('auth/password/reset/', views.PasswordResetView.as_view(), name='password-reset'),
    path('auth/password/confirm/', views.PasswordConfirmView.as_view(), name='password-confirm'),
    path('auth/password/change/', views.PasswordChangeView.as_view(), name='password-change'),
    
    # 2FA endpoints
    path('2fa/send-code/', views.Send2FACodeView.as_view(), name='send-2fa-code'),
    path('2fa/verify-code/', views.Verify2FACodeView.as_view(), name='verify-2fa-code'),
    
    # User profile endpoints
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/update/', views.UpdateProfileView.as_view(), name='update-profile'),
    path('profile/avatar/', views.AvatarUploadView.as_view(), name='avatar-upload'),
    path('profile/preferences/', views.UserPreferencesView.as_view(), name='user-preferences'),
    path('profile/delete/', views.DeleteAccountView.as_view(), name='delete-account'),
    
    # User management endpoints
    path('users/<uuid:pk>/activate/', views.ActivateUserView.as_view(), name='activate-user'),
    path('users/<uuid:pk>/deactivate/', views.DeactivateUserView.as_view(), name='deactivate-user'),
    path('users/<uuid:pk>/roles/', views.UserRolesView.as_view(), name='user-roles'),
    path('users/<uuid:pk>/permissions/', views.UserPermissionsView.as_view(), name='user-permissions'),
    
    # Role management endpoints
    path('roles/<uuid:pk>/permissions/', views.RolePermissionsView.as_view(), name='role-permissions'),
    path('roles/<uuid:pk>/users/', views.RoleUsersView.as_view(), name='role-users'),
    path('roles/<uuid:pk>/clone/', views.CloneRoleView.as_view(), name='clone-role'),
    
    # Session management endpoints
    path('sessions/', views.SessionListView.as_view(), name='session-list'),
    path('sessions/<uuid:pk>/terminate/', views.TerminateSessionView.as_view(), name='terminate-session'),
    path('sessions/terminate-all/', views.TerminateAllSessionsView.as_view(), name='terminate-all-sessions'),
    
    # Audit and activity endpoints
    path('audit/logs/', views.AuditLogView.as_view(), name='audit-logs'),
    path('audit/activity/', views.UserActivityView.as_view(), name='user-activity'),
    
    # Security and usage endpoints
    path('security/settings/', views.SecuritySettingsView.as_view(), name='security-settings'),
    path('usage/', views.UserUsageView.as_view(), name='user-usage'),
    path('performance/', views.UserPerformanceView.as_view(), name='user-performance'),
    path('engagement/', views.UserEngagementView.as_view(), name='user-engagement'),
]