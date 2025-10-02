from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid


class KPI(models.Model):
    """Key Performance Indicators for the mining operation"""
    KPI_TYPES = [
        ('production', 'Production'),
        ('financial', 'Financial'),
        ('operational', 'Operational'),
        ('quality', 'Quality'),
        ('safety', 'Safety'),
        ('environmental', 'Environmental'),
    ]
    
    CALCULATION_TYPES = [
        ('sum', 'Sum'),
        ('average', 'Average'),
        ('count', 'Count'),
        ('percentage', 'Percentage'),
        ('ratio', 'Ratio'),
        ('custom', 'Custom Formula'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    kpi_type = models.CharField(max_length=20, choices=KPI_TYPES)
    calculation_type = models.CharField(max_length=20, choices=CALCULATION_TYPES)
    
    # Calculation configuration
    formula = models.TextField(help_text="Formula or calculation logic")
    data_source = models.CharField(max_length=100, help_text="Source table or model")
    target_field = models.CharField(max_length=100, help_text="Field to calculate from")
    
    # Thresholds and targets
    target_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    warning_threshold = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    critical_threshold = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    
    # Display configuration
    unit = models.CharField(max_length=20, blank=True)
    decimal_places = models.IntegerField(default=2)
    is_percentage = models.BooleanField(default=False)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_analytics_kpis')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'kpis'
        verbose_name = 'KPI'
        verbose_name_plural = 'KPIs'
    
    def __str__(self):
        return f"{self.name} ({self.get_kpi_type_display()})"


class KPIMeasurement(models.Model):
    """Historical KPI measurements"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kpi = models.ForeignKey(KPI, on_delete=models.CASCADE, related_name='measurements')
    
    # Measurement data
    value = models.DecimalField(max_digits=15, decimal_places=4)
    measurement_date = models.DateField()
    measurement_time = models.TimeField(null=True, blank=True)
    
    # Context
    period = models.CharField(max_length=20, blank=True)  # daily, weekly, monthly
    shift = models.CharField(max_length=20, blank=True)
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Status
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_measurements')
    verified_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'kpi_measurements'
        ordering = ['-measurement_date', '-measurement_time']
        unique_together = ['kpi', 'measurement_date', 'period']
    
    def __str__(self):
        return f"{self.kpi.name}: {self.value} on {self.measurement_date}"


class Dashboard(models.Model):
    """Dashboard configuration for different user roles"""
    DASHBOARD_TYPES = [
        ('executive', 'Executive Dashboard'),
        ('operations', 'Operations Dashboard'),
        ('financial', 'Financial Dashboard'),
        ('production', 'Production Dashboard'),
        ('custom', 'Custom Dashboard'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    dashboard_type = models.CharField(max_length=20, choices=DASHBOARD_TYPES)
    
    # Layout configuration
    layout_config = models.JSONField(default=dict, help_text="Dashboard layout configuration")
    refresh_interval = models.IntegerField(default=300, help_text="Refresh interval in seconds")
    
    # Access control
    is_public = models.BooleanField(default=False)
    allowed_roles = models.JSONField(default=list, help_text="List of allowed role names")
    allowed_users = models.ManyToManyField(User, blank=True, related_name='analytics_dashboards')
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_analytics_dashboards')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'dashboards'
    
    def __str__(self):
        return f"{self.name} ({self.get_dashboard_type_display()})"


class DashboardWidget(models.Model):
    """Widgets that can be added to dashboards"""
    WIDGET_TYPES = [
        ('chart', 'Chart'),
        ('metric', 'Metric'),
        ('table', 'Table'),
        ('gauge', 'Gauge'),
        ('progress', 'Progress Bar'),
        ('alert', 'Alert Panel'),
    ]
    
    CHART_TYPES = [
        ('line', 'Line Chart'),
        ('bar', 'Bar Chart'),
        ('pie', 'Pie Chart'),
        ('area', 'Area Chart'),
        ('scatter', 'Scatter Plot'),
        ('heatmap', 'Heatmap'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dashboard = models.ForeignKey(Dashboard, on_delete=models.CASCADE, related_name='widgets')
    name = models.CharField(max_length=100)
    widget_type = models.CharField(max_length=20, choices=WIDGET_TYPES)
    chart_type = models.CharField(max_length=20, choices=CHART_TYPES, null=True, blank=True)
    
    # Data configuration
    data_source = models.CharField(max_length=100)
    query_config = models.JSONField(default=dict, help_text="Query configuration for the widget")
    
    # Display configuration
    position = models.JSONField(default=dict, help_text="Widget position and size")
    display_config = models.JSONField(default=dict, help_text="Display configuration")
    
    # KPI association
    kpi = models.ForeignKey(KPI, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'dashboard_widgets'
        ordering = ['dashboard', 'position']
    
    def __str__(self):
        return f"{self.name} ({self.get_widget_type_display()})"


class PredictiveModel(models.Model):
    """Machine learning models for predictive analytics"""
    MODEL_TYPES = [
        ('regression', 'Regression'),
        ('classification', 'Classification'),
        ('time_series', 'Time Series'),
        ('clustering', 'Clustering'),
    ]
    
    ALGORITHM_TYPES = [
        ('random_forest', 'Random Forest'),
        ('xgboost', 'XGBoost'),
        ('linear_regression', 'Linear Regression'),
        ('logistic_regression', 'Logistic Regression'),
        ('neural_network', 'Neural Network'),
        ('lstm', 'LSTM'),
        ('arima', 'ARIMA'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    model_type = models.CharField(max_length=20, choices=MODEL_TYPES)
    algorithm = models.CharField(max_length=20, choices=ALGORITHM_TYPES)
    
    # Model configuration
    target_variable = models.CharField(max_length=100)
    feature_variables = models.JSONField(default=list)
    hyperparameters = models.JSONField(default=dict)
    
    # Training configuration
    training_data_source = models.CharField(max_length=100)
    validation_split = models.DecimalField(max_digits=3, decimal_places=2, default=0.2)
    test_split = models.DecimalField(max_digits=3, decimal_places=2, default=0.2)
    
    # Model performance
    accuracy = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    precision = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    recall = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    f1_score = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    
    # Model files
    model_file_path = models.CharField(max_length=255, blank=True)
    scaler_file_path = models.CharField(max_length=255, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_trained = models.BooleanField(default=False)
    last_trained = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_analytics_predictive_models')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'predictive_models'
    
    def __str__(self):
        return f"{self.name} ({self.get_model_type_display()})"


class Prediction(models.Model):
    """Predictions made by ML models"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    model = models.ForeignKey(PredictiveModel, on_delete=models.CASCADE, related_name='predictions')
    
    # Prediction data
    input_data = models.JSONField(help_text="Input features used for prediction")
    predicted_value = models.DecimalField(max_digits=15, decimal_places=4)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=4, null=True, blank=True)
    
    # Context
    prediction_date = models.DateTimeField()
    target_date = models.DateField(null=True, blank=True)
    
    # Actual value (for validation)
    actual_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    is_accurate = models.BooleanField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'predictions'
        ordering = ['-prediction_date']
    
    def __str__(self):
        return f"{self.model.name}: {self.predicted_value} on {self.prediction_date}"


class AnomalyDetection(models.Model):
    """Anomaly detection configuration and results"""
    ANOMALY_TYPES = [
        ('statistical', 'Statistical'),
        ('machine_learning', 'Machine Learning'),
        ('rule_based', 'Rule Based'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    anomaly_type = models.CharField(max_length=20, choices=ANOMALY_TYPES)
    
    # Detection configuration
    data_source = models.CharField(max_length=100)
    target_field = models.CharField(max_length=100)
    detection_config = models.JSONField(default=dict)
    
    # Thresholds
    sensitivity = models.DecimalField(max_digits=3, decimal_places=2, default=0.95)
    threshold_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_analytics_anomaly_detections')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'anomaly_detections'
    
    def __str__(self):
        return f"{self.name} ({self.get_anomaly_type_display()})"


class AnomalyAlert(models.Model):
    """Anomaly alerts generated by detection systems"""
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    anomaly_detection = models.ForeignKey(AnomalyDetection, on_delete=models.CASCADE, related_name='alerts')
    
    # Alert data
    detected_value = models.DecimalField(max_digits=15, decimal_places=4)
    expected_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    deviation_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    severity = models.CharField(max_length=20, choices=SEVERITY_LEVELS)
    
    # Context
    detection_date = models.DateTimeField()
    data_point_date = models.DateTimeField()
    
    # Status
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_anomaly_alerts')
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'anomaly_alerts'
        ordering = ['-detection_date']
    
    def __str__(self):
        return f"{self.anomaly_detection.name} - {self.severity} on {self.detection_date}"


class TrendAnalysis(models.Model):
    """Trend analysis results"""
    TREND_TYPES = [
        ('increasing', 'Increasing'),
        ('decreasing', 'Decreasing'),
        ('stable', 'Stable'),
        ('seasonal', 'Seasonal'),
        ('cyclical', 'Cyclical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    kpi = models.ForeignKey(KPI, on_delete=models.CASCADE, related_name='trend_analyses')
    
    # Analysis results
    trend_type = models.CharField(max_length=20, choices=TREND_TYPES)
    trend_strength = models.DecimalField(max_digits=3, decimal_places=2, help_text="Correlation coefficient")
    slope = models.DecimalField(max_digits=10, decimal_places=4, help_text="Rate of change")
    
    # Time period
    start_date = models.DateField()
    end_date = models.DateField()
    analysis_date = models.DateTimeField(auto_now_add=True)
    
    # Confidence
    confidence_level = models.DecimalField(max_digits=3, decimal_places=2, default=0.95)
    p_value = models.DecimalField(max_digits=10, decimal_places=6, null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'trend_analyses'
        ordering = ['-analysis_date']
    
    def __str__(self):
        return f"{self.kpi.name} - {self.get_trend_type_display()} ({self.start_date} to {self.end_date})"
