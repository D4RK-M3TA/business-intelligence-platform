"""
Admin configuration for accounts app
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User, Group
from django.utils.html import format_html
from .models import UserProfile, UserActivity, UserSession
from mfa.models import MFASettings


# Custom Group Admin with better organization
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'user_count')
    search_fields = ('name',)
    
    def user_count(self, obj):
        return obj.user_set.count()
    user_count.short_description = 'Users'

# Unregister the default Group admin and register our custom one
admin.site.unregister(Group)
admin.site.register(Group, GroupAdmin)


# Custom User Admin with 2FA management
class UserAdmin(BaseUserAdmin):
    list_display = BaseUserAdmin.list_display + ('mfa_status', 'mfa_enabled_date')
    list_filter = BaseUserAdmin.list_filter + ('mfa_settings__is_enabled',)
    
    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if obj:  # Editing existing user
            fieldsets += (
                ('2FA Settings', {
                    'fields': ('mfa_status_display', 'mfa_actions'),
                    'classes': ('collapse',),
                    'description': 'Manage two-factor authentication settings for this user.',
                }),
            )
        return fieldsets
    
    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))
        readonly_fields.extend(['mfa_status_display', 'mfa_actions'])
        return readonly_fields
    
    def mfa_status(self, obj):
        try:
            mfa_settings = obj.mfa_settings
            if mfa_settings.is_enabled:
                return format_html('<span style="color: green;">✓ Enabled</span>')
            else:
                return format_html('<span style="color: red;">✗ Disabled</span>')
        except MFASettings.DoesNotExist:
            return format_html('<span style="color: gray;">Not Configured</span>')
    mfa_status.short_description = '2FA Status'
    
    def mfa_enabled_date(self, obj):
        try:
            mfa_settings = obj.mfa_settings
            if mfa_settings.is_enabled:
                return mfa_settings.updated_at.strftime('%Y-%m-%d %H:%M')
            return '-'
        except MFASettings.DoesNotExist:
            return '-'
    mfa_enabled_date.short_description = '2FA Enabled'
    
    def mfa_status_display(self, obj):
        return self.mfa_status(obj)
    mfa_status_display.short_description = 'Current Status'
    
    def mfa_actions(self, obj):
        try:
            mfa_settings = obj.mfa_settings
            if mfa_settings.is_enabled:
                return format_html(
                    '<a href="/admin/mfa/mfasettings/{}/change/" class="button">Manage 2FA</a> '
                    '<a href="/admin/mfa/mfasettings/{}/change/" class="button">View Settings</a>',
                    mfa_settings.id, mfa_settings.id
                )
            else:
                return format_html(
                    '<a href="/admin/mfa/mfasettings/add/?user={}" class="button">Enable 2FA</a>',
                    obj.id
                )
        except MFASettings.DoesNotExist:
            return format_html(
                '<a href="/admin/mfa/mfasettings/add/?user={}" class="button">Enable 2FA</a>',
                obj.id
            )
    mfa_actions.short_description = 'Actions'
    
    actions = ['enable_2fa_for_users', 'disable_2fa_for_users', 'create_mfa_settings']
    
    def enable_2fa_for_users(self, request, queryset):
        count = 0
        for user in queryset:
            if not user.is_superuser:  # Skip superusers
                mfa_settings, created = MFASettings.objects.get_or_create(user=user)
                mfa_settings.is_enabled = True
                mfa_settings.save()
                count += 1
        self.message_user(request, f'2FA enabled for {count} users.')
    enable_2fa_for_users.short_description = "Enable 2FA for selected users"
    
    def disable_2fa_for_users(self, request, queryset):
        count = 0
        for user in queryset:
            try:
                mfa_settings = user.mfa_settings
                mfa_settings.is_enabled = False
                mfa_settings.save()
                count += 1
            except MFASettings.DoesNotExist:
                pass
        self.message_user(request, f'2FA disabled for {count} users.')
    disable_2fa_for_users.short_description = "Disable 2FA for selected users"
    
    def create_mfa_settings(self, request, queryset):
        count = 0
        for user in queryset:
            if not user.is_superuser:  # Skip superusers
                mfa_settings, created = MFASettings.objects.get_or_create(user=user)
                if created:
                    mfa_settings.generate_secret_key()
                    mfa_settings.generate_backup_codes()
                    count += 1
        self.message_user(request, f'MFA settings created for {count} users.')
    create_mfa_settings.short_description = "Create MFA settings for selected users"


# Unregister the default User admin and register our custom one
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'department', 'employee_id', 'created_at')
    list_filter = ('department', 'created_at')
    search_fields = ('user__username', 'user__email', 'department', 'employee_id')
    readonly_fields = ('created_at', 'updated_at')


# UserActivity and UserSession are managed in the security app admin
# to avoid duplication and maintain centralized security monitoring