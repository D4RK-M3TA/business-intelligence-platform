from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json

class ChurnPrediction(models.Model):
    """Model to store customer churn predictions"""
    
    RISK_CHOICES = [
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
        ('critical', 'Critical Risk'),
    ]
    
    customer_id = models.CharField(max_length=100, db_index=True)
    customer_name = models.CharField(max_length=200, blank=True, null=True)
    churn_probability = models.FloatField()
    risk_segment = models.CharField(max_length=20, choices=RISK_CHOICES)
    predicted_volume_change_pct = models.FloatField()
    confidence_score = models.FloatField()
    
    # Feature contributions (stored as JSON)
    top_drivers = models.JSONField(default=list)
    
    # Recommendations (stored as JSON)
    recommendations = models.JSONField(default=list)
    
    # Model metadata
    model_version = models.CharField(max_length=50)
    prediction_date = models.DateTimeField(default=timezone.now)
    as_of_date = models.DateField(default=timezone.now)
    
    # Business metrics
    current_revenue = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    potential_lost_revenue = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    retention_cost_estimate = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    roi_estimate = models.FloatField(null=True, blank=True)
    
    # Status tracking
    is_contacted = models.BooleanField(default=False)
    contact_date = models.DateTimeField(null=True, blank=True)
    contacted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    contact_notes = models.TextField(blank=True)
    
    # Retention actions
    retention_action_taken = models.CharField(max_length=100, blank=True)
    action_date = models.DateTimeField(null=True, blank=True)
    action_result = models.CharField(max_length=50, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'churn_predictions'
        indexes = [
            models.Index(fields=['customer_id', 'prediction_date']),
            models.Index(fields=['risk_segment', 'prediction_date']),
            models.Index(fields=['churn_probability']),
        ]
        ordering = ['-prediction_date', '-churn_probability']
    
    def __str__(self):
        return f"{self.customer_id} - {self.risk_segment} ({self.churn_probability:.1%})"
    
    @property
    def is_high_risk(self):
        return self.risk_segment in ['high', 'critical']
    
    @property
    def formatted_probability(self):
        return f"{self.churn_probability:.1%}"
    
    @property
    def formatted_volume_change(self):
        return f"{self.predicted_volume_change_pct:+.1f}%"
    
    @property
    def formatted_roi(self):
        if self.roi_estimate:
            return f"{self.roi_estimate:.1f}x"
        return "N/A"

class ChurnModelMetrics(models.Model):
    """Model to store churn model performance metrics"""
    
    model_version = models.CharField(max_length=50, unique=True)
    training_date = models.DateTimeField()
    
    # Performance metrics
    auc_score = models.FloatField()
    precision = models.FloatField()
    recall = models.FloatField()
    f1_score = models.FloatField()
    
    # Business metrics
    total_customers = models.IntegerField()
    high_risk_customers = models.IntegerField()
    predicted_churn_rate = models.FloatField()
    
    # Feature importance (stored as JSON)
    feature_importance = models.JSONField(default=dict)
    
    # Model configuration
    config = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'churn_model_metrics'
        ordering = ['-training_date']
    
    def __str__(self):
        return f"{self.model_version} - {self.training_date.strftime('%Y-%m-%d')}"

class CustomerRetentionAction(models.Model):
    """Model to track retention actions taken for customers"""
    
    ACTION_TYPES = [
        ('contact', 'Customer Contact'),
        ('discount', 'Discount Offer'),
        ('service', 'Service Improvement'),
        ('training', 'Customer Training'),
        ('visit', 'Site Visit'),
        ('other', 'Other'),
    ]
    
    RESULT_CHOICES = [
        ('successful', 'Successful'),
        ('partial', 'Partially Successful'),
        ('failed', 'Failed'),
        ('pending', 'Pending'),
    ]
    
    customer_id = models.CharField(max_length=100, db_index=True)
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    action_description = models.TextField()
    
    # Action details
    cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    expected_revenue_impact = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Execution
    planned_date = models.DateField()
    executed_date = models.DateTimeField(null=True, blank=True)
    executed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Results
    result = models.CharField(max_length=20, choices=RESULT_CHOICES, default='pending')
    actual_revenue_impact = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    # Related prediction
    churn_prediction = models.ForeignKey(ChurnPrediction, on_delete=models.CASCADE, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'customer_retention_actions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.customer_id} - {self.action_type} ({self.result})"

class ChurnAlert(models.Model):
    """Model to store churn alerts for high-risk customers"""
    
    ALERT_TYPES = [
        ('new_high_risk', 'New High Risk Customer'),
        ('risk_increased', 'Risk Level Increased'),
        ('no_contact', 'No Contact Made'),
        ('action_overdue', 'Action Overdue'),
    ]
    
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    customer_id = models.CharField(max_length=100, db_index=True)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    
    title = models.CharField(max_length=200)
    message = models.TextField()
    
    # Alert details
    churn_probability = models.FloatField()
    risk_segment = models.CharField(max_length=20)
    
    # Status
    is_read = models.BooleanField(default=False)
    is_resolved = models.BooleanField(default=False)
    read_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_alerts')
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    # Related prediction
    churn_prediction = models.ForeignKey(ChurnPrediction, on_delete=models.CASCADE, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'churn_alerts'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer_id', 'is_resolved']),
            models.Index(fields=['severity', 'is_resolved']),
        ]
    
    def __str__(self):
        return f"{self.customer_id} - {self.alert_type} ({self.severity})"
