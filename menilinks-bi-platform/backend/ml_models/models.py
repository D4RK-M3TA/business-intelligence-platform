"""
ML models for project prediction and sales forecasting
"""
from django.db import models
from django.contrib.auth import get_user_model
import json

User = get_user_model()


class MLModel(models.Model):
    """Machine Learning model metadata"""
    MODEL_TYPES = [
        ('project_duration', 'Project Duration Prediction'),
        ('project_cost', 'Project Cost Prediction'),
        ('sales_forecast', 'Sales Forecasting'),
        ('anomaly_detection', 'Anomaly Detection'),
        ('cost_optimization', 'Cost Optimization'),
    ]
    
    ALGORITHMS = [
        ('random_forest', 'Random Forest'),
        ('xgboost', 'XGBoost'),
        ('linear_regression', 'Linear Regression'),
        ('neural_network', 'Neural Network'),
        ('isolation_forest', 'Isolation Forest'),
    ]
    
    STATUS_CHOICES = [
        ('training', 'Training'),
        ('active', 'Active'),
        ('deprecated', 'Deprecated'),
        ('failed', 'Failed'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    model_type = models.CharField(max_length=30, choices=MODEL_TYPES)
    algorithm = models.CharField(max_length=30, choices=ALGORITHMS)
    version = models.CharField(max_length=20, default='1.0.0')
    file_path = models.CharField(max_length=500)
    feature_columns = models.JSONField(default=list, help_text="List of feature column names")
    target_columns = models.JSONField(default=list, help_text="List of target column names")
    hyperparameters = models.JSONField(default=dict, help_text="Model hyperparameters")
    performance_metrics = models.JSONField(default=dict, help_text="Model performance metrics")
    training_data_info = models.JSONField(default=dict, help_text="Training data information")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='training')
    is_active = models.BooleanField(default=False)
    trained_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['model_type', 'version']
    
    def __str__(self):
        return f"{self.name} v{self.version} ({self.status})"


class Prediction(models.Model):
    """Model prediction results"""
    model = models.ForeignKey(MLModel, on_delete=models.CASCADE)
    input_data = models.JSONField(help_text="Input features used for prediction")
    prediction_result = models.JSONField(help_text="Prediction output")
    confidence_score = models.FloatField(null=True, blank=True)
    prediction_date = models.DateTimeField(auto_now_add=True)
    requested_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-prediction_date']
    
    def __str__(self):
        return f"{self.model.name} prediction at {self.prediction_date}"


class ModelTrainingJob(models.Model):
    """Model training job tracking"""
    JOB_STATUS = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    model = models.ForeignKey(MLModel, on_delete=models.CASCADE)
    job_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=JOB_STATUS, default='pending')
    training_config = models.JSONField(default=dict, help_text="Training configuration")
    progress_percentage = models.IntegerField(default=0)
    log_output = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Training job {self.job_id} - {self.status}"


class AnomalyDetection(models.Model):
    """Anomaly detection results"""
    ANOMALY_TYPES = [
        ('cost', 'Cost Anomaly'),
        ('production', 'Production Anomaly'),
        ('sales', 'Sales Anomaly'),
        ('operational', 'Operational Anomaly'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    anomaly_type = models.CharField(max_length=20, choices=ANOMALY_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    description = models.TextField()
    detected_value = models.JSONField(help_text="Anomalous data point")
    expected_range = models.JSONField(help_text="Expected value range")
    confidence_score = models.FloatField()
    data_source = models.CharField(max_length=100)
    detection_timestamp = models.DateTimeField(auto_now_add=True)
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-detection_timestamp']
    
    def __str__(self):
        return f"{self.anomaly_type} anomaly - {self.severity}"


class WhatIfScenario(models.Model):
    """What-if analysis scenarios"""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    scenario_parameters = models.JSONField(help_text="Scenario input parameters")
    baseline_data = models.JSONField(help_text="Baseline data for comparison")
    scenario_results = models.JSONField(help_text="Scenario analysis results")
    impact_analysis = models.JSONField(help_text="Impact analysis summary")
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class ModelPerformanceMetric(models.Model):
    """Model performance tracking over time"""
    METRIC_TYPES = [
        ('accuracy', 'Accuracy'),
        ('precision', 'Precision'),
        ('recall', 'Recall'),
        ('f1_score', 'F1 Score'),
        ('mse', 'Mean Squared Error'),
        ('mae', 'Mean Absolute Error'),
        ('r2_score', 'R² Score'),
        ('rmse', 'Root Mean Squared Error'),
    ]
    
    model = models.ForeignKey(MLModel, on_delete=models.CASCADE)
    metric_type = models.CharField(max_length=20, choices=METRIC_TYPES)
    metric_value = models.FloatField()
    evaluation_date = models.DateTimeField(auto_now_add=True)
    test_data_info = models.JSONField(default=dict, help_text="Test data information")
    
    class Meta:
        ordering = ['-evaluation_date']
    
    def __str__(self):
        return f"{self.model.name} - {self.metric_type}: {self.metric_value}"


class FeatureImportance(models.Model):
    """Feature importance tracking for model interpretability"""
    model = models.ForeignKey(MLModel, on_delete=models.CASCADE)
    feature_name = models.CharField(max_length=100)
    importance_score = models.FloatField()
    importance_rank = models.IntegerField()
    calculated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['importance_rank']
        unique_together = ['model', 'feature_name']
    
    def __str__(self):
        return f"{self.model.name} - {self.feature_name}: {self.importance_score}"


class CostOptimizationRecommendation(models.Model):
    """Cost optimization recommendations"""
    RECOMMENDATION_TYPES = [
        ('fuel', 'Fuel Cost Optimization'),
        ('labor', 'Labor Cost Optimization'),
        ('maintenance', 'Maintenance Cost Optimization'),
        ('transport', 'Transport Cost Optimization'),
        ('utilities', 'Utilities Cost Optimization'),
        ('general', 'General Cost Optimization'),
    ]
    
    PRIORITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    recommendation_type = models.CharField(max_length=20, choices=RECOMMENDATION_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    current_cost = models.DecimalField(max_digits=15, decimal_places=2)
    projected_savings = models.DecimalField(max_digits=15, decimal_places=2)
    implementation_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    roi_percentage = models.FloatField(help_text="Return on Investment percentage")
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS)
    implementation_timeline = models.CharField(max_length=100)
    supporting_data = models.JSONField(default=dict, help_text="Supporting analysis data")
    is_implemented = models.BooleanField(default=False)
    implemented_at = models.DateTimeField(null=True, blank=True)
    actual_savings = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-priority', '-projected_savings']
    
    def __str__(self):
        return f"{self.title} - ZAR {self.projected_savings} savings"