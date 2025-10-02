"""
Security Admin Configuration
"""

from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import (
    SecurityEvent, UserSession, DataAccessLog, SecurityPolicy, ComplianceReport,
    UserLoginLog, UserAccessLog, UserActivity, AdminActivityLog, AuditLog,
    SecurityIncident, Role, UserRole, ResourcePermission
)


@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'event_type', 'severity', 'user', 'ip_address', 'description_short']
    list_filter = ['event_type', 'severity', 'timestamp']
    search_fields = ['user__username', 'ip_address', 'description']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'
    
    def description_short(self, obj):
        return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
    description_short.short_description = 'Description'


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_key_short', 'ip_address', 'status', 'created_at', 'last_activity', 'is_expired_display']
    list_filter = ['status', 'is_secure', 'is_mobile', 'created_at']
    search_fields = ['user__username', 'ip_address', 'session_key']
    readonly_fields = ['id', 'created_at', 'last_activity']
    
    def session_key_short(self, obj):
        return obj.session_key[:8] + '...'
    session_key_short.short_description = 'Session Key'
    
    def is_expired_display(self, obj):
        if obj.is_expired():
            return format_html('<span style="color: red;">Expired</span>')
        else:
            return format_html('<span style="color: green;">Active</span>')
    is_expired_display.short_description = 'Status'


@admin.register(DataAccessLog)
class DataAccessLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user', 'access_type', 'resource_type', 'resource_name', 'data_sensitivity', 'ip_address']
    list_filter = ['access_type', 'resource_type', 'data_sensitivity', 'timestamp']
    search_fields = ['user__username', 'resource_name', 'ip_address']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'


@admin.register(SecurityPolicy)
class SecurityPolicyAdmin(admin.ModelAdmin):
    list_display = ['name', 'policy_type', 'is_active', 'version', 'created_by', 'created_at']
    list_filter = ['policy_type', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def get_model_perms(self, request):
        """Customize model permissions display"""
        perms = super().get_model_perms(request)
        perms['add'] = perms.get('add', False)
        perms['change'] = perms.get('change', False)
        perms['delete'] = perms.get('delete', False)
        return perms


@admin.register(ComplianceReport)
class ComplianceReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'report_type', 'start_date', 'end_date', 'generated_by', 'generated_at', 'is_archived']
    list_filter = ['report_type', 'is_archived', 'generated_at']
    search_fields = ['title', 'description']
    readonly_fields = ['id', 'generated_at']
    date_hierarchy = 'generated_at'


@admin.register(UserLoginLog)
class UserLoginLogAdmin(admin.ModelAdmin):
    list_display = ['login_time', 'user_display', 'username', 'status_display', 'ip_address', 'session_duration_display']
    list_filter = ['status', 'login_time', 'ip_address']
    search_fields = ['user__username', 'username', 'ip_address']
    readonly_fields = ['id', 'login_time', 'session_duration_display']
    date_hierarchy = 'login_time'
    ordering = ['-login_time']
    
    fieldsets = (
        ('Login Information', {
            'fields': ('user', 'username', 'status', 'login_time', 'logout_time', 'session_duration_display')
        }),
        ('Technical Details', {
            'fields': ('ip_address', 'user_agent', 'session_key', 'location', 'device_info')
        }),
        ('Failure Information', {
            'fields': ('failure_reason',),
            'classes': ('collapse',)
        }),
    )
    
    def user_display(self, obj):
        if obj.user:
            url = reverse('admin:auth_user_change', args=[obj.user.id])
            return format_html('<a href="{}">{}</a>', url, obj.user.username)
        return obj.username
    user_display.short_description = 'User'
    
    def status_display(self, obj):
        colors = {
            'success': 'green',
            'failed': 'red',
            'blocked': 'orange'
        }
        color = colors.get(obj.status, 'black')
        return format_html('<span style="color: {};">{}</span>', color, obj.get_status_display())
    status_display.short_description = 'Status'
    
    def session_duration_display(self, obj):
        duration = obj.session_duration
        if duration:
            hours, remainder = divmod(duration.total_seconds(), 3600)
            minutes, seconds = divmod(remainder, 60)
            return f"{int(hours)}h {int(minutes)}m {int(seconds)}s"
        return "Active"
    session_duration_display.short_description = 'Session Duration'


@admin.register(UserAccessLog)
class UserAccessLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user', 'access_type', 'resource_short', 'method', 'status_code_display', 'ip_address', 'duration_display']
    list_filter = ['access_type', 'method', 'status_code', 'timestamp']
    search_fields = ['user__username', 'resource', 'ip_address']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    fieldsets = (
        ('Access Information', {
            'fields': ('user', 'access_type', 'resource', 'resource_type', 'method', 'status_code')
        }),
        ('Technical Details', {
            'fields': ('ip_address', 'user_agent', 'timestamp', 'duration', 'data_size')
        }),
        ('Additional Data', {
            'fields': ('additional_data',),
            'classes': ('collapse',)
        }),
    )
    
    def resource_short(self, obj):
        return obj.resource[:50] + '...' if len(obj.resource) > 50 else obj.resource
    resource_short.short_description = 'Resource'
    
    def status_code_display(self, obj):
        if obj.status_code:
            if 200 <= obj.status_code < 300:
                color = 'green'
            elif 300 <= obj.status_code < 400:
                color = 'blue'
            elif 400 <= obj.status_code < 500:
                color = 'orange'
            else:
                color = 'red'
            return format_html('<span style="color: {};">{}</span>', color, obj.status_code)
        return '-'
    status_code_display.short_description = 'Status'
    
    def duration_display(self, obj):
        if obj.duration:
            return f"{obj.duration:.2f}s"
        return '-'
    duration_display.short_description = 'Duration'


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'user', 'activity_type', 'description_short', 'resource_short', 'ip_address']
    list_filter = ['activity_type', 'timestamp']
    search_fields = ['user__username', 'description', 'resource', 'ip_address']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    def get_model_perms(self, request):
        """Customize model permissions display"""
        perms = super().get_model_perms(request)
        perms['add'] = perms.get('add', False)
        perms['change'] = perms.get('change', False)
        perms['delete'] = perms.get('delete', False)
        return perms
    
    fieldsets = (
        ('Activity Information', {
            'fields': ('user', 'activity_type', 'description', 'resource', 'timestamp')
        }),
        ('Technical Details', {
            'fields': ('ip_address', 'user_agent', 'session_id')
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
    )
    
    def description_short(self, obj):
        return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
    description_short.short_description = 'Description'
    
    def resource_short(self, obj):
        return obj.resource[:30] + '...' if len(obj.resource) > 30 else obj.resource
    resource_short.short_description = 'Resource'


@admin.register(AdminActivityLog)
class AdminActivityLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'admin_user', 'action_type', 'action_description_short', 'target_user', 'ip_address']
    list_filter = ['action_type', 'timestamp']
    search_fields = ['admin_user__username', 'target_user__username', 'action_description', 'resource_affected']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    fieldsets = (
        ('Admin Action', {
            'fields': ('admin_user', 'action_type', 'action_description', 'target_user', 'resource_affected')
        }),
        ('Change Details', {
            'fields': ('old_values', 'new_values'),
            'classes': ('collapse',)
        }),
        ('Technical Details', {
            'fields': ('ip_address', 'user_agent', 'timestamp', 'session_id')
        }),
    )
    
    def action_description_short(self, obj):
        return obj.action_description[:50] + '...' if len(obj.action_description) > 50 else obj.action_description
    action_description_short.short_description = 'Action'


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'event_type', 'event_category', 'user', 'action', 'risk_level_display', 'user_ip']
    list_filter = ['event_category', 'event_type', 'risk_level', 'timestamp']
    search_fields = ['user__username', 'action', 'resource', 'user_ip']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'
    ordering = ['-timestamp']
    
    fieldsets = (
        ('Event Information', {
            'fields': ('event_type', 'event_category', 'action', 'resource', 'resource_type', 'risk_level')
        }),
        ('User Information', {
            'fields': ('user', 'user_ip', 'user_agent', 'session_id')
        }),
        ('Request Details', {
            'fields': ('request_method', 'request_path', 'request_data', 'response_status', 'response_data'),
            'classes': ('collapse',)
        }),
        ('Data Changes', {
            'fields': ('old_values', 'new_values'),
            'classes': ('collapse',)
        }),
        ('Compliance', {
            'fields': ('compliance_tags', 'processing_time', 'additional_data'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'timestamp'),
            'classes': ('collapse',)
        }),
    )
    
    def risk_level_display(self, obj):
        colors = {
            'low': 'green',
            'medium': 'orange',
            'high': 'red',
            'critical': 'darkred'
        }
        color = colors.get(obj.risk_level, 'black')
        return format_html('<span style="color: {};">{}</span>', color, obj.get_risk_level_display())
    risk_level_display.short_description = 'Risk Level'


@admin.register(SecurityIncident)
class SecurityIncidentAdmin(admin.ModelAdmin):
    list_display = ['detected_at', 'incident_type', 'severity_display', 'user', 'ip_address', 'status_display']
    list_filter = ['incident_type', 'severity', 'status', 'detected_at']
    search_fields = ['description', 'ip_address', 'user__username']
    readonly_fields = ['id', 'detected_at']
    date_hierarchy = 'detected_at'
    ordering = ['-detected_at']
    
    fieldsets = (
        ('Incident Information', {
            'fields': ('incident_type', 'severity', 'description', 'status')
        }),
        ('User & Request Details', {
            'fields': ('user', 'ip_address', 'user_agent', 'request_path', 'request_method', 'request_data')
        }),
        ('Resolution', {
            'fields': ('resolution_notes', 'resolved_by', 'resolved_at'),
            'classes': ('collapse',)
        }),
        ('Additional Data', {
            'fields': ('additional_data',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'detected_at'),
            'classes': ('collapse',)
        }),
    )
    
    def severity_display(self, obj):
        colors = {
            'low': 'green',
            'medium': 'orange',
            'high': 'red',
            'critical': 'darkred'
        }
        color = colors.get(obj.severity, 'black')
        return format_html('<span style="color: {};">{}</span>', color, obj.get_severity_display())
    severity_display.short_description = 'Severity'
    
    def status_display(self, obj):
        colors = {
            'open': 'red',
            'investigating': 'orange',
            'resolved': 'green',
            'false_positive': 'gray'
        }
        color = colors.get(obj.status, 'black')
        return format_html('<span style="color: {};">{}</span>', color, obj.get_status_display())
    status_display.short_description = 'Status'
    
    actions = ['mark_as_resolved', 'mark_as_false_positive']
    
    def mark_as_resolved(self, request, queryset):
        updated = queryset.update(status='resolved', resolved_by=request.user, resolved_at=timezone.now())
        self.message_user(request, f'{updated} incidents marked as resolved.')
    mark_as_resolved.short_description = "Mark selected incidents as resolved"
    
    def mark_as_false_positive(self, request, queryset):
        updated = queryset.update(status='false_positive', resolved_by=request.user, resolved_at=timezone.now())
        self.message_user(request, f'{updated} incidents marked as false positives.')
    mark_as_false_positive.short_description = "Mark selected incidents as false positives"


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description_short', 'is_active', 'user_count', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['permissions']
    
    def description_short(self, obj):
        return obj.description[:50] + '...' if len(obj.description) > 50 else obj.description
    description_short.short_description = 'Description'
    
    def user_count(self, obj):
        return obj.user_assignments.filter(is_active=True).count()
    user_count.short_description = 'Active Users'


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'assigned_by', 'assigned_at', 'expires_at', 'is_active']
    list_filter = ['is_active', 'assigned_at', 'expires_at']
    search_fields = ['user__username', 'role__name', 'assigned_by__username']
    readonly_fields = ['assigned_at']
    date_hierarchy = 'assigned_at'
    
    fieldsets = (
        ('Assignment Information', {
            'fields': ('user', 'role', 'assigned_by', 'is_active')
        }),
        ('Validity Period', {
            'fields': ('assigned_at', 'expires_at')
        }),
    )


@admin.register(ResourcePermission)
class ResourcePermissionAdmin(admin.ModelAdmin):
    list_display = ['role', 'resource_type', 'permission_type', 'resource_id', 'conditions_short']
    list_filter = ['resource_type', 'permission_type', 'role']
    search_fields = ['role__name', 'resource_id']
    readonly_fields = []
    
    def conditions_short(self, obj):
        if obj.conditions:
            return str(obj.conditions)[:30] + '...' if len(str(obj.conditions)) > 30 else str(obj.conditions)
        return '-'
    conditions_short.short_description = 'Conditions'
