"""
Admin configuration for MFA app
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import MFASettings, MFADevice, BackupCode


@admin.register(MFASettings)
class MFASettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'is_enabled', 'created_at', 'updated_at', 'email_otp_status')
    list_filter = ('is_enabled', 'created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at', 'email_otp_status')
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('MFA Configuration', {
            'fields': ('is_enabled', 'secret_key')
        }),
        ('Email OTP Settings', {
            'fields': ('email_otp', 'email_otp_expiry')
        }),
        ('Backup Codes', {
            'fields': ('backup_codes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def email_otp_status(self, obj):
        if obj.email_otp and obj.email_otp_expiry:
            from django.utils import timezone
            if obj.email_otp_expiry > timezone.now():
                return format_html('<span style="color: green;">Active</span>')
            else:
                return format_html('<span style="color: red;">Expired</span>')
        return format_html('<span style="color: gray;">None</span>')
    email_otp_status.short_description = 'Email OTP Status'
    
    actions = ['enable_2fa', 'disable_2fa', 'regenerate_secret_key']
    
    def enable_2fa(self, request, queryset):
        updated = queryset.update(is_enabled=True)
        self.message_user(request, f'{updated} users have had 2FA enabled.')
    enable_2fa.short_description = "Enable 2FA for selected users"
    
    def disable_2fa(self, request, queryset):
        updated = queryset.update(is_enabled=False)
        self.message_user(request, f'{updated} users have had 2FA disabled.')
    disable_2fa.short_description = "Disable 2FA for selected users"
    
    def regenerate_secret_key(self, request, queryset):
        for mfa_setting in queryset:
            mfa_setting.generate_secret_key()
        self.message_user(request, f'{queryset.count()} secret keys have been regenerated.')
    regenerate_secret_key.short_description = "Regenerate secret keys for selected users"


@admin.register(MFADevice)
class MFADeviceAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'device_type', 'is_enabled', 'is_primary', 'last_used', 'created_at')
    list_filter = ('device_type', 'is_enabled', 'is_primary', 'created_at')
    search_fields = ('user__username', 'user__email', 'name')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Device Information', {
            'fields': ('user', 'name', 'device_type')
        }),
        ('Device Status', {
            'fields': ('is_enabled', 'is_primary', 'last_used')
        }),
        ('Security', {
            'fields': ('secret_key',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['enable_devices', 'disable_devices', 'regenerate_secret_keys']
    
    def enable_devices(self, request, queryset):
        updated = queryset.update(is_enabled=True)
        self.message_user(request, f'{updated} devices have been enabled.')
    enable_devices.short_description = "Enable selected devices"
    
    def disable_devices(self, request, queryset):
        updated = queryset.update(is_enabled=False)
        self.message_user(request, f'{updated} devices have been disabled.')
    disable_devices.short_description = "Disable selected devices"
    
    def regenerate_secret_keys(self, request, queryset):
        for device in queryset:
            device.generate_secret_key()
        self.message_user(request, f'{queryset.count()} secret keys have been regenerated.')
    regenerate_secret_keys.short_description = "Regenerate secret keys for selected devices"


@admin.register(BackupCode)
class BackupCodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'is_used', 'created_at', 'used_at')
    list_filter = ('is_used', 'created_at', 'used_at')
    search_fields = ('user__username', 'user__email', 'code')
    readonly_fields = ('id', 'created_at')
    fieldsets = (
        ('Code Information', {
            'fields': ('user', 'code', 'is_used', 'used_at')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )