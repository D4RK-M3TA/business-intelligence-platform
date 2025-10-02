"""
Security Models for Menilinks BI Platform
"""

from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
import uuid
import json

User = get_user_model()


class Role(models.Model):
    """
    Custom role model for RBAC
    """
    
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    permissions = models.ManyToManyField('auth.Permission', blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'security_roles'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class UserRole(models.Model):
    """
    User role assignment
    """
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_assignments')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_roles')
    assigned_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'security_user_roles'
        unique_together = ['user', 'role']
    
    def __str__(self):
        return f"{self.user.username} - {self.role.name}"


class ResourcePermission(models.Model):
    """
    Resource-specific permissions
    """
    
    RESOURCE_TYPES = [
        ('dashboard', 'Dashboard'),
        ('analytics', 'Analytics'),
        ('reports', 'Reports'),
        ('data_ingestion', 'Data Ingestion'),
        ('ml_models', 'ML Models'),
        ('users', 'User Management'),
        ('settings', 'Settings'),
        ('audit', 'Audit Logs'),
    ]
    
    PERMISSION_TYPES = [
        ('view', 'View'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('export', 'Export'),
        ('import', 'Import'),
        ('admin', 'Admin'),
    ]
    
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='resource_permissions')
    resource_type = models.CharField(max_length=50, choices=RESOURCE_TYPES)
    permission_type = models.CharField(max_length=20, choices=PERMISSION_TYPES)
    resource_id = models.CharField(max_length=100, blank=True)  # Specific resource ID
    conditions = models.JSONField(default=dict, blank=True)  # Additional conditions
    
    class Meta:
        db_table = 'security_resource_permissions'
        unique_together = ['role', 'resource_type', 'permission_type', 'resource_id']
    
    def __str__(self):
        return f"{self.role.name} - {self.resource_type}:{self.permission_type}"


class SecurityEvent(models.Model):
    """
    Security events and incidents tracking
    """
    
    EVENT_TYPES = [
        ('login_success', 'Successful Login'),
        ('login_failed', 'Failed Login'),
        ('logout', 'Logout'),
        ('password_change', 'Password Change'),
        ('mfa_enabled', 'MFA Enabled'),
        ('mfa_disabled', 'MFA Disabled'),
        ('data_access', 'Data Access'),
        ('data_modification', 'Data Modification'),
        ('file_upload', 'File Upload'),
        ('api_access', 'API Access'),
        ('suspicious_activity', 'Suspicious Activity'),
        ('rate_limit_exceeded', 'Rate Limit Exceeded'),
        ('unauthorized_access', 'Unauthorized Access'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_type = models.CharField(max_length=30, choices=EVENT_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS, default='low')
    
    # User and session information
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    session_id = models.CharField(max_length=100, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    
    # Event details
    description = models.TextField()
    resource = models.CharField(max_length=200, blank=True)
    request_path = models.CharField(max_length=500, blank=True)
    request_method = models.CharField(max_length=10, blank=True)
    
    # Additional data
    metadata = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'security_events'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['event_type', 'timestamp']),
            models.Index(fields=['severity', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.get_event_type_display()} - {self.severity} at {self.timestamp}"


class UserSession(models.Model):
    """
    Enhanced user session tracking
    """
    
    SESSION_STATUS = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('terminated', 'Terminated'),
        ('suspicious', 'Suspicious'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='security_sessions')
    session_key = models.CharField(max_length=100, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    device_info = models.JSONField(default=dict, blank=True)
    
    # Session management
    status = models.CharField(max_length=20, choices=SESSION_STATUS, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()
    
    # Security features
    is_secure = models.BooleanField(default=False)  # HTTPS
    is_mobile = models.BooleanField(default=False)
    location = models.CharField(max_length=100, blank=True)
    
    # Additional metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'user_sessions'
        ordering = ['-last_activity']
    
    def __str__(self):
        return f"Session {self.session_key[:8]}... for {self.user.username}"
    
    def is_expired(self):
        """Check if session is expired"""
        return timezone.now() > self.expires_at
    
    def extend_session(self, hours=24):
        """Extend session expiration"""
        self.expires_at = timezone.now() + timedelta(hours=hours)
        self.save()


class DataAccessLog(models.Model):
    """
    Detailed data access logging
    """
    
    ACCESS_TYPES = [
        ('read', 'Read'),
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('export', 'Export'),
        ('import', 'Import'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    session = models.ForeignKey(UserSession, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Access details
    access_type = models.CharField(max_length=20, choices=ACCESS_TYPES)
    resource_type = models.CharField(max_length=50)  # e.g., 'sales_data', 'financial_report'
    resource_id = models.CharField(max_length=100, blank=True)
    resource_name = models.CharField(max_length=200, blank=True)
    
    # Request details
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    request_path = models.CharField(max_length=500)
    request_method = models.CharField(max_length=10)
    
    # Data details
    data_sensitivity = models.CharField(max_length=20, choices=[
        ('public', 'Public'),
        ('internal', 'Internal'),
        ('confidential', 'Confidential'),
        ('restricted', 'Restricted'),
    ], default='internal')
    
    # Compliance
    compliance_tags = models.JSONField(default=list, blank=True)
    retention_period = models.IntegerField(default=2555)  # days (7 years)
    
    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    processing_time = models.FloatField(null=True, blank=True)
    additional_data = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'data_access_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['resource_type', 'timestamp']),
            models.Index(fields=['data_sensitivity', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.access_type} {self.resource_type} by {self.user or 'Anonymous'}"


class SecurityPolicy(models.Model):
    """
    Security policies and rules
    """
    
    POLICY_TYPES = [
        ('password', 'Password Policy'),
        ('session', 'Session Policy'),
        ('data_access', 'Data Access Policy'),
        ('file_upload', 'File Upload Policy'),
        ('api_access', 'API Access Policy'),
        ('audit', 'Audit Policy'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    policy_type = models.CharField(max_length=30, choices=POLICY_TYPES)
    description = models.TextField()
    
    # Policy configuration
    configuration = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_policies')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    version = models.CharField(max_length=20, default='1.0')
    
    class Meta:
        db_table = 'security_policies'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_policy_type_display()})"


class AuditLog(models.Model):
    """
    Comprehensive audit log for all system activities
    """
    
    # Event identification
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_type = models.CharField(max_length=50, help_text="Type of event (login, data_access, data_modification, etc.)")
    event_category = models.CharField(max_length=30, choices=[
        ('authentication', 'Authentication'),
        ('authorization', 'Authorization'),
        ('data_access', 'Data Access'),
        ('data_modification', 'Data Modification'),
        ('system', 'System'),
        ('security', 'Security'),
        ('api', 'API'),
    ])
    
    # User information
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    user_ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    session_id = models.CharField(max_length=100, blank=True)
    
    # Event details
    action = models.CharField(max_length=100, help_text="Specific action performed")
    resource = models.CharField(max_length=200, blank=True, help_text="Resource accessed or modified")
    resource_type = models.CharField(max_length=50, blank=True, help_text="Type of resource (model, file, etc.)")
    
    # Request/Response details
    request_method = models.CharField(max_length=10, blank=True)
    request_path = models.CharField(max_length=500, blank=True)
    request_data = models.JSONField(default=dict, blank=True, help_text="Request data (sanitized)")
    response_status = models.IntegerField(null=True, blank=True)
    response_data = models.JSONField(default=dict, blank=True, help_text="Response data (sanitized)")
    
    # Data changes
    old_values = models.JSONField(default=dict, blank=True, help_text="Previous values (for modifications)")
    new_values = models.JSONField(default=dict, blank=True, help_text="New values (for modifications)")
    
    # Security and compliance
    risk_level = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ], default='low')
    compliance_tags = models.JSONField(default=list, blank=True, help_text="Compliance requirements (GDPR, SOX, etc.)")
    
    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    processing_time = models.FloatField(null=True, blank=True, help_text="Request processing time in seconds")
    additional_data = models.JSONField(default=dict, blank=True, help_text="Additional event metadata")
    
    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['event_type', 'timestamp']),
            models.Index(fields=['risk_level', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.event_type} - {self.action} by {self.user or 'Anonymous'} at {self.timestamp}"


class SecurityIncident(models.Model):
    """
    Security incident tracking
    """
    
    INCIDENT_TYPES = [
        ('failed_login', 'Failed Login Attempt'),
        ('suspicious_activity', 'Suspicious Activity'),
        ('data_breach', 'Data Breach Attempt'),
        ('unauthorized_access', 'Unauthorized Access'),
        ('rate_limit_exceeded', 'Rate Limit Exceeded'),
        ('sql_injection', 'SQL Injection Attempt'),
        ('xss_attempt', 'XSS Attempt'),
        ('file_upload_abuse', 'File Upload Abuse'),
        ('api_abuse', 'API Abuse'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    incident_type = models.CharField(max_length=30, choices=INCIDENT_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS)
    
    # Incident details
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Request details
    request_path = models.CharField(max_length=500, blank=True)
    request_method = models.CharField(max_length=10, blank=True)
    request_data = models.JSONField(default=dict, blank=True)
    
    # Response and resolution
    status = models.CharField(max_length=20, choices=[
        ('open', 'Open'),
        ('investigating', 'Investigating'),
        ('resolved', 'Resolved'),
        ('false_positive', 'False Positive'),
    ], default='open')
    
    resolution_notes = models.TextField(blank=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_incidents')
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    detected_at = models.DateTimeField(auto_now_add=True)
    additional_data = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'security_incidents'
        ordering = ['-detected_at']
    
    def __str__(self):
        return f"{self.get_incident_type_display()} - {self.severity} at {self.detected_at}"


class ComplianceReport(models.Model):
    """
    Compliance reports and audit trails
    """
    
    REPORT_TYPES = [
        ('data_access', 'Data Access Report'),
        ('security_incidents', 'Security Incidents Report'),
        ('user_activity', 'User Activity Report'),
        ('data_retention', 'Data Retention Report'),
        ('gdpr', 'GDPR Compliance Report'),
        ('sox', 'SOX Compliance Report'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report_type = models.CharField(max_length=30, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Report period
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    
    # Report data
    report_data = models.JSONField(default=dict)
    file_path = models.CharField(max_length=500, blank=True)
    
    # Metadata
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    is_archived = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'compliance_reports'
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.title} ({self.get_report_type_display()})"


class UserLoginLog(models.Model):
    """
    Track user login activities
    """
    
    LOGIN_STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('blocked', 'Blocked'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='security_login_logs')
    username = models.CharField(max_length=150, help_text="Username used for login attempt")
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=LOGIN_STATUS_CHOICES, default='success')
    session_key = models.CharField(max_length=100, blank=True)
    failure_reason = models.CharField(max_length=200, blank=True, help_text="Reason for failed login")
    location = models.CharField(max_length=200, blank=True, help_text="Geographic location if available")
    device_info = models.JSONField(default=dict, blank=True, help_text="Device and browser information")
    
    class Meta:
        db_table = 'security_user_login_logs'
        ordering = ['-login_time']
        indexes = [
            models.Index(fields=['user', 'login_time']),
            models.Index(fields=['ip_address', 'login_time']),
            models.Index(fields=['status', 'login_time']),
        ]
    
    def __str__(self):
        user_display = self.user.username if self.user else self.username
        return f"{user_display} - {self.get_status_display()} at {self.login_time.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def session_duration(self):
        """Calculate session duration if logout time is available"""
        if self.logout_time:
            return self.logout_time - self.login_time
        return None


class UserAccessLog(models.Model):
    """
    Track user access to different parts of the system
    """
    
    ACCESS_TYPE_CHOICES = [
        ('page_view', 'Page View'),
        ('api_call', 'API Call'),
        ('file_download', 'File Download'),
        ('data_export', 'Data Export'),
        ('report_generation', 'Report Generation'),
        ('admin_action', 'Admin Action'),
        ('search', 'Search'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='security_access_logs')
    access_type = models.CharField(max_length=30, choices=ACCESS_TYPE_CHOICES, default='page_view')
    resource = models.CharField(max_length=500, help_text="Resource accessed (URL, endpoint, file, etc.)")
    resource_type = models.CharField(max_length=100, blank=True, help_text="Type of resource (page, API, file, etc.)")
    method = models.CharField(max_length=10, blank=True, help_text="HTTP method (GET, POST, etc.)")
    status_code = models.IntegerField(null=True, blank=True, help_text="HTTP status code")
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    duration = models.FloatField(null=True, blank=True, help_text="Request duration in seconds")
    data_size = models.IntegerField(null=True, blank=True, help_text="Data size in bytes")
    additional_data = models.JSONField(default=dict, blank=True, help_text="Additional request/response data")
    
    class Meta:
        db_table = 'security_user_access_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['access_type', 'timestamp']),
            models.Index(fields=['resource', 'timestamp']),
            models.Index(fields=['ip_address', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_access_type_display()} - {self.resource}"


class UserActivity(models.Model):
    """
    Comprehensive user activity tracking
    """
    
    ACTIVITY_TYPE_CHOICES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('page_view', 'Page View'),
        ('api_call', 'API Call'),
        ('data_access', 'Data Access'),
        ('file_operation', 'File Operation'),
        ('search', 'Search'),
        ('export', 'Export'),
        ('import', 'Import'),
        ('admin_action', 'Admin Action'),
        ('security_event', 'Security Event'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='security_activities')
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_TYPE_CHOICES)
    description = models.TextField(help_text="Description of the activity")
    resource = models.CharField(max_length=500, blank=True, help_text="Resource involved in the activity")
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=100, blank=True)
    metadata = models.JSONField(default=dict, blank=True, help_text="Additional metadata about the activity")
    
    class Meta:
        db_table = 'security_user_activities'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['activity_type', 'timestamp']),
            models.Index(fields=['ip_address', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"


class AdminActivityLog(models.Model):
    """
    Specialized logging for admin activities
    """
    
    ACTION_TYPE_CHOICES = [
        ('user_management', 'User Management'),
        ('permission_change', 'Permission Change'),
        ('role_assignment', 'Role Assignment'),
        ('system_config', 'System Configuration'),
        ('data_management', 'Data Management'),
        ('security_action', 'Security Action'),
        ('backup_restore', 'Backup/Restore'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    admin_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='security_admin_activities')
    action_type = models.CharField(max_length=30, choices=ACTION_TYPE_CHOICES)
    action_description = models.TextField(help_text="Description of the admin action")
    target_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                                   related_name='admin_actions_against', help_text="User affected by this action")
    resource_affected = models.CharField(max_length=500, blank=True, help_text="Resource affected by this action")
    old_values = models.JSONField(default=dict, blank=True, help_text="Previous values before change")
    new_values = models.JSONField(default=dict, blank=True, help_text="New values after change")
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    session_id = models.CharField(max_length=100, blank=True)
    
    class Meta:
        db_table = 'security_admin_activity_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['admin_user', 'timestamp']),
            models.Index(fields=['action_type', 'timestamp']),
            models.Index(fields=['target_user', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.admin_user.username} - {self.get_action_type_display()} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
