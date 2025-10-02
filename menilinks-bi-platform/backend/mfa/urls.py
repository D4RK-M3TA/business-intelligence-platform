from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'devices', views.MFADeviceViewSet)
router.register(r'backup-codes', views.BackupCodeViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # MFA setup endpoints
    path('setup/', views.MFASetupView.as_view(), name='mfa-setup'),
    path('setup/qr-code/', views.QRCodeView.as_view(), name='qr-code'),
    path('setup/verify/', views.MFAVerificationView.as_view(), name='mfa-verification'),
    path('setup/complete/', views.MFACompleteView.as_view(), name='mfa-complete'),
    
    # MFA authentication endpoints
    path('authenticate/', views.MFAAuthenticateView.as_view(), name='mfa-authenticate'),
    path('authenticate/totp/', views.TOTPAuthenticateView.as_view(), name='totp-authenticate'),
    path('authenticate/backup/', views.BackupCodeAuthenticateView.as_view(), name='backup-authenticate'),
    
    # MFA device management
    path('devices/<uuid:pk>/enable/', views.EnableDeviceView.as_view(), name='enable-device'),
    path('devices/<uuid:pk>/disable/', views.DisableDeviceView.as_view(), name='disable-device'),
    path('devices/<uuid:pk>/regenerate/', views.RegenerateDeviceView.as_view(), name='regenerate-device'),
    
    # Backup codes management
    path('backup-codes/generate/', views.GenerateBackupCodesView.as_view(), name='generate-backup-codes'),
    path('backup-codes/regenerate/', views.RegenerateBackupCodesView.as_view(), name='regenerate-backup-codes'),
    path('backup-codes/validate/', views.ValidateBackupCodeView.as_view(), name='validate-backup-code'),
    
    # MFA settings
    path('settings/', views.MFASettingsView.as_view(), name='mfa-settings'),
    path('settings/update/', views.UpdateMFASettingsView.as_view(), name='update-mfa-settings'),
    path('settings/reset/', views.ResetMFASettingsView.as_view(), name='reset-mfa-settings'),
    
    # MFA recovery
    path('recovery/initiate/', views.InitiateRecoveryView.as_view(), name='initiate-recovery'),
    path('recovery/verify/', views.VerifyRecoveryView.as_view(), name='verify-recovery'),
    path('recovery/complete/', views.CompleteRecoveryView.as_view(), name='complete-recovery'),
    
    # MFA analytics
    path('analytics/usage/', views.MFAUsageView.as_view(), name='mfa-usage'),
    path('analytics/security/', views.MFASecurityView.as_view(), name='mfa-security'),
    path('analytics/events/', views.MFAEventsView.as_view(), name='mfa-events'),
] 