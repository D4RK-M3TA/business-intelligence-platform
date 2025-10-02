"""
Dashboard models for KPIs, widgets, and dashboard configurations
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
import json

User = get_user_model()


class KPI(models.Model):
    """Key Performance Indicator model"""
    KPI_TYPES = [
        ('financial', 'Financial'),
        ('operational', 'Operational'),
        ('production', 'Production'),
        ('sales', 'Sales'),
        ('cost', 'Cost'),
        ('efficiency', 'Efficiency'),
    ]
    
    CALCULATION_METHODS = [
        ('sum', 'Sum'),
        ('average', 'Average'),
        ('count', 'Count'),
        ('percentage', 'Percentage'),
        ('ratio', 'Ratio'),
        ('custom', 'Custom Formula'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    kpi_type = models.CharField(max_length=20, choices=KPI_TYPES)
    calculation_method = models.CharField(max_length=20, choices=CALCULATION_METHODS)
    formula = models.TextField(help_text="SQL query or calculation formula")
    unit = models.CharField(max_length=50, blank=True, help_text="e.g., ZAR, %, kg, tons")
    target_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    current_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    previous_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    update_frequency = models.CharField(
        max_length=20,
        choices=[
            ('real_time', 'Real Time'),
            ('hourly', 'Hourly'),
            ('daily', 'Daily'),
            ('weekly', 'Weekly'),
            ('monthly', 'Monthly'),
        ],
        default='daily'
    )
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_dashboard_kpis')
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.kpi_type})"
    
    @property
    def percentage_change(self):
        """Calculate percentage change from previous value"""
        if self.previous_value and self.current_value:
            return ((self.current_value - self.previous_value) / self.previous_value) * 100
        return None
    
    @property
    def target_achievement(self):
        """Calculate target achievement percentage"""
        if self.target_value and self.current_value:
            return (self.current_value / self.target_value) * 100
        return None


class Widget(models.Model):
    """Dashboard widget model"""
    WIDGET_TYPES = [
        ('kpi_card', 'KPI Card'),
        ('line_chart', 'Line Chart'),
        ('bar_chart', 'Bar Chart'),
        ('pie_chart', 'Pie Chart'),
        ('table', 'Data Table'),
        ('gauge', 'Gauge'),
        ('heatmap', 'Heatmap'),
        ('scatter_plot', 'Scatter Plot'),
        ('area_chart', 'Area Chart'),
        ('donut_chart', 'Donut Chart'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    widget_type = models.CharField(max_length=20, choices=WIDGET_TYPES)
    data_source = models.TextField(help_text="SQL query or data source configuration")
    configuration = models.JSONField(default=dict, help_text="Widget-specific configuration")
    position_x = models.IntegerField(default=0)
    position_y = models.IntegerField(default=0)
    width = models.IntegerField(default=4)
    height = models.IntegerField(default=4)
    is_active = models.BooleanField(default=True)
    refresh_interval = models.IntegerField(default=300, help_text="Refresh interval in seconds")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_dashboard_widgets')
    
    class Meta:
        ordering = ['position_y', 'position_x']
    
    def __str__(self):
        return f"{self.name} ({self.widget_type})"


class Dashboard(models.Model):
    """Dashboard model"""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_template = models.BooleanField(default=False)
    is_public = models.BooleanField(default=False)
    layout_config = models.JSONField(default=dict, help_text="Dashboard layout configuration")
    widgets = models.ManyToManyField(Widget, through='DashboardWidget')
    allowed_roles = models.ManyToManyField(Group, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_dashboard_dashboards')
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class DashboardWidget(models.Model):
    """Through model for Dashboard-Widget relationship"""
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE)
    widget = models.ForeignKey(Widget, on_delete=models.CASCADE)
    position_x = models.IntegerField(default=0)
    position_y = models.IntegerField(default=0)
    width = models.IntegerField(default=4)
    height = models.IntegerField(default=4)
    widget_config = models.JSONField(default=dict, help_text="Dashboard-specific widget configuration")
    is_visible = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['dashboard', 'widget']
        ordering = ['position_y', 'position_x']
    
    def __str__(self):
        return f"{self.dashboard.name} - {self.widget.name}"


class Alert(models.Model):
    """Alert model for KPI thresholds and anomalies"""
    ALERT_TYPES = [
        ('threshold', 'Threshold Alert'),
        ('anomaly', 'Anomaly Detection'),
        ('trend', 'Trend Alert'),
        ('target', 'Target Achievement'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    kpi = models.ForeignKey(KPI, on_delete=models.CASCADE, null=True, blank=True)
    condition = models.TextField(help_text="Alert condition logic")
    threshold_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    notification_emails = models.JSONField(default=list, help_text="List of email addresses for notifications")
    last_triggered = models.DateTimeField(null=True, blank=True)
    trigger_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_dashboard_alerts')
    
    class Meta:
        ordering = ['-severity', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.severity})"


class AlertInstance(models.Model):
    """Individual alert instance/trigger"""
    alert = models.ForeignKey(Alert, on_delete=models.CASCADE)
    triggered_at = models.DateTimeField(auto_now_add=True)
    value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    message = models.TextField()
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-triggered_at']
    
    def __str__(self):
        return f"{self.alert.name} - {self.triggered_at}"


class Report(models.Model):
    """Automated report model"""
    REPORT_TYPES = [
        ('daily', 'Daily Report'),
        ('weekly', 'Weekly Report'),
        ('monthly', 'Monthly Report'),
        ('quarterly', 'Quarterly Report'),
        ('custom', 'Custom Report'),
    ]
    
    FORMATS = [
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
        ('html', 'HTML'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    format = models.CharField(max_length=10, choices=FORMATS, default='pdf')
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, null=True, blank=True)
    kpis = models.ManyToManyField(KPI, blank=True)
    schedule = models.CharField(max_length=100, help_text="Cron expression for scheduling")
    recipients = models.JSONField(default=list, help_text="List of email addresses")
    is_active = models.BooleanField(default=True)
    last_generated = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_dashboard_reports')
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.report_type})"


class ReportInstance(models.Model):
    """Individual report generation instance"""
    report = models.ForeignKey(Report, on_delete=models.CASCADE)
    generated_at = models.DateTimeField(auto_now_add=True)
    file_path = models.CharField(max_length=500)
    file_size = models.IntegerField(null=True, blank=True)
    generation_time = models.DurationField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('generating', 'Generating'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='pending'
    )
    error_message = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.report.name} - {self.generated_at}"