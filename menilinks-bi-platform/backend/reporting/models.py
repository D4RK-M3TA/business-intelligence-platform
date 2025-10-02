from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid


class ReportTemplate(models.Model):
    """Templates for generating reports"""
    REPORT_TYPES = [
        ('kpi', 'KPI Report'),
        ('financial', 'Financial Report'),
        ('operational', 'Operational Report'),
        ('production', 'Production Report'),
        ('sales', 'Sales Report'),
        ('custom', 'Custom Report'),
    ]
    
    FORMAT_TYPES = [
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
        ('html', 'HTML'),
        ('json', 'JSON'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    format_type = models.CharField(max_length=20, choices=FORMAT_TYPES)
    
    # Template configuration
    template_file = models.FileField(upload_to='report_templates/', null=True, blank=True)
    template_config = models.JSONField(default=dict, help_text="Template configuration")
    
    # Data configuration
    data_source = models.CharField(max_length=100, help_text="Primary data source")
    query_config = models.JSONField(default=dict, help_text="Query configuration")
    parameters_config = models.JSONField(default=list, help_text="Required parameters")
    
    # Styling and branding
    styling_config = models.JSONField(default=dict, help_text="Styling and branding configuration")
    logo_file = models.FileField(upload_to='report_logos/', null=True, blank=True)
    
    # Access control
    is_public = models.BooleanField(default=False)
    allowed_roles = models.JSONField(default=list)
    allowed_users = models.ManyToManyField(User, blank=True, related_name='reporting_templates')
    
    # Status
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_reporting_templates')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_templates'
        ordering = ['report_type', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.get_report_type_display()})"


class ScheduledReport(models.Model):
    """Scheduled report generation"""
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
        ('custom', 'Custom'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    # Template and configuration
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='scheduled_reports')
    parameters = models.JSONField(default=dict, help_text="Report parameters")
    
    # Scheduling configuration
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    custom_schedule = models.CharField(max_length=100, blank=True, help_text="Custom cron expression")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    next_run = models.DateTimeField(null=True, blank=True)
    
    # Recipients
    recipients = models.JSONField(default=list, help_text="List of recipient emails")
    cc_recipients = models.JSONField(default=list, help_text="CC recipients")
    bcc_recipients = models.JSONField(default=list, help_text="BCC recipients")
    
    # Delivery configuration
    subject_template = models.CharField(max_length=200, help_text="Email subject template")
    message_template = models.TextField(blank=True, help_text="Email message template")
    attach_report = models.BooleanField(default=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    last_run = models.DateTimeField(null=True, blank=True)
    last_status = models.CharField(max_length=20, blank=True)
    error_message = models.TextField(blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_scheduled_reports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'scheduled_reports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.frequency})"


class GeneratedReport(models.Model):
    """Generated report instances"""
    STATUS_CHOICES = [
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    
    # Report configuration
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='generated_reports')
    scheduled_report = models.ForeignKey(ScheduledReport, on_delete=models.SET_NULL, null=True, blank=True, related_name='generated_reports')
    
    # Generation parameters
    parameters = models.JSONField(default=dict, help_text="Parameters used for generation")
    generation_date = models.DateTimeField(auto_now_add=True)
    
    # File information
    file_path = models.FileField(upload_to='generated_reports/', null=True, blank=True)
    file_size = models.BigIntegerField(null=True, blank=True)
    file_format = models.CharField(max_length=20, blank=True)
    
    # Status and metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='generating')
    error_message = models.TextField(blank=True)
    processing_time = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, help_text="Processing time in seconds")
    
    # Recipients and delivery
    recipients = models.JSONField(default=list)
    sent_at = models.DateTimeField(null=True, blank=True)
    delivery_status = models.CharField(max_length=20, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_generated_reports')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'generated_reports'
        ordering = ['-generation_date']
    
    def __str__(self):
        return f"{self.name} - {self.generation_date}"


class ReportSection(models.Model):
    """Sections within a report template"""
    SECTION_TYPES = [
        ('header', 'Header'),
        ('summary', 'Summary'),
        ('chart', 'Chart'),
        ('table', 'Table'),
        ('metric', 'Metric'),
        ('text', 'Text'),
        ('image', 'Image'),
        ('footer', 'Footer'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='sections')
    name = models.CharField(max_length=100)
    section_type = models.CharField(max_length=20, choices=SECTION_TYPES)
    
    # Section configuration
    order = models.IntegerField(default=0, help_text="Display order in report")
    content_config = models.JSONField(default=dict, help_text="Section content configuration")
    styling_config = models.JSONField(default=dict, help_text="Section styling")
    
    # Data configuration
    data_source = models.CharField(max_length=100, blank=True)
    query_config = models.JSONField(default=dict, help_text="Data query configuration")
    
    # Conditional display
    display_condition = models.TextField(blank=True, help_text="Condition for displaying this section")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_sections'
        ordering = ['template', 'order']
    
    def __str__(self):
        return f"{self.template.name} - {self.name}"


class ReportParameter(models.Model):
    """Parameters for report templates"""
    PARAMETER_TYPES = [
        ('text', 'Text'),
        ('number', 'Number'),
        ('date', 'Date'),
        ('datetime', 'DateTime'),
        ('select', 'Select'),
        ('multiselect', 'Multi-Select'),
        ('boolean', 'Boolean'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='parameters')
    name = models.CharField(max_length=100)
    parameter_type = models.CharField(max_length=20, choices=PARAMETER_TYPES)
    
    # Parameter configuration
    label = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    default_value = models.CharField(max_length=255, blank=True)
    is_required = models.BooleanField(default=False)
    
    # Validation
    validation_rules = models.JSONField(default=dict, help_text="Validation rules")
    options = models.JSONField(default=list, help_text="Options for select parameters")
    
    # Display configuration
    order = models.IntegerField(default=0)
    is_hidden = models.BooleanField(default=False)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_parameters'
        ordering = ['template', 'order']
        unique_together = ['template', 'name']
    
    def __str__(self):
        return f"{self.template.name} - {self.name}"


class ReportDelivery(models.Model):
    """Report delivery tracking"""
    DELIVERY_STATUS = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
        ('bounced', 'Bounced'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report = models.ForeignKey(GeneratedReport, on_delete=models.CASCADE, related_name='deliveries')
    
    # Delivery information
    recipient = models.CharField(max_length=255)
    delivery_method = models.CharField(max_length=20, default='email')
    status = models.CharField(max_length=20, choices=DELIVERY_STATUS, default='pending')
    
    # Attempt tracking
    attempt_count = models.IntegerField(default=0)
    last_attempt = models.DateTimeField(null=True, blank=True)
    next_attempt = models.DateTimeField(null=True, blank=True)
    
    # Response data
    response_code = models.CharField(max_length=10, blank=True)
    response_message = models.TextField(blank=True)
    
    # Timing
    scheduled_at = models.DateTimeField()
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'report_deliveries'
        ordering = ['-scheduled_at']
    
    def __str__(self):
        return f"{self.report.name} -> {self.recipient} ({self.get_status_display()})"


class ReportAnalytics(models.Model):
    """Analytics for report usage and performance"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    
    # Generation metrics
    total_reports_generated = models.IntegerField(default=0)
    reports_by_type = models.JSONField(default=dict, help_text="Report count by type")
    reports_by_format = models.JSONField(default=dict, help_text="Report count by format")
    
    # Performance metrics
    average_generation_time = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, help_text="Seconds")
    success_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Percentage")
    
    # Delivery metrics
    total_deliveries = models.IntegerField(default=0)
    successful_deliveries = models.IntegerField(default=0)
    failed_deliveries = models.IntegerField(default=0)
    delivery_success_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Percentage")
    
    # Usage metrics
    unique_users = models.IntegerField(default=0)
    most_used_templates = models.JSONField(default=list, help_text="Most used report templates")
    
    # Storage metrics
    total_storage_used = models.BigIntegerField(default=0, help_text="Storage used in bytes")
    average_file_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Average file size in bytes")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'report_analytics'
        ordering = ['-date']
        unique_together = ['date']
    
    def __str__(self):
        return f"Report Analytics for {self.date}"


class ReportArchive(models.Model):
    """Archive configuration for old reports"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    # Archive configuration
    retention_days = models.IntegerField(default=365, help_text="Days to retain reports")
    archive_location = models.CharField(max_length=255, help_text="Archive storage location")
    compression_enabled = models.BooleanField(default=True)
    
    # Schedule
    archive_frequency = models.CharField(max_length=20, default='daily', help_text="How often to run archiving")
    last_archive_run = models.DateTimeField(null=True, blank=True)
    next_archive_run = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_report_archives')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_archives'
    
    def __str__(self):
        return f"{self.name} ({self.retention_days} days retention)"


class ReportExport(models.Model):
    """Export configuration for reports"""
    EXPORT_FORMATS = [
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
        ('json', 'JSON'),
        ('xml', 'XML'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='exports')
    name = models.CharField(max_length=100)
    
    # Export configuration
    export_format = models.CharField(max_length=20, choices=EXPORT_FORMATS)
    export_config = models.JSONField(default=dict, help_text="Export-specific configuration")
    
    # File configuration
    filename_template = models.CharField(max_length=200, help_text="Filename template with variables")
    include_timestamp = models.BooleanField(default=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_report_exports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'report_exports'
    
    def __str__(self):
        return f"{self.template.name} - {self.name} ({self.export_format})"
