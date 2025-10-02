from rest_framework import serializers
from .models import ChurnPrediction, ChurnModelMetrics, CustomerRetentionAction, ChurnAlert

class ChurnPredictionSerializer(serializers.ModelSerializer):
    """Serializer for ChurnPrediction model"""
    
    formatted_probability = serializers.ReadOnlyField()
    formatted_volume_change = serializers.ReadOnlyField()
    formatted_roi = serializers.ReadOnlyField()
    is_high_risk = serializers.ReadOnlyField()
    
    # Convert DecimalField to float for JSON serialization
    current_revenue = serializers.FloatField(read_only=True)
    potential_lost_revenue = serializers.FloatField(read_only=True)
    retention_cost_estimate = serializers.FloatField(read_only=True)
    
    class Meta:
        model = ChurnPrediction
        fields = [
            'id', 'customer_id', 'customer_name', 'churn_probability', 'risk_segment',
            'predicted_volume_change_pct', 'confidence_score', 'top_drivers', 'recommendations',
            'model_version', 'prediction_date', 'as_of_date', 'current_revenue',
            'potential_lost_revenue', 'retention_cost_estimate', 'roi_estimate',
            'is_contacted', 'contact_date', 'contacted_by', 'contact_notes',
            'retention_action_taken', 'action_date', 'action_result',
            'formatted_probability', 'formatted_volume_change', 'formatted_roi', 'is_high_risk',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class ChurnPredictionListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing churn predictions"""
    
    formatted_probability = serializers.ReadOnlyField()
    formatted_volume_change = serializers.ReadOnlyField()
    is_high_risk = serializers.ReadOnlyField()
    
    # Convert DecimalField to float for JSON serialization
    current_revenue = serializers.FloatField(read_only=True)
    potential_lost_revenue = serializers.FloatField(read_only=True)
    
    class Meta:
        model = ChurnPrediction
        fields = [
            'id', 'customer_id', 'customer_name', 'churn_probability', 'risk_segment',
            'predicted_volume_change_pct', 'confidence_score', 'model_version',
            'prediction_date', 'as_of_date', 'current_revenue', 'potential_lost_revenue',
            'is_contacted', 'formatted_probability', 'formatted_volume_change', 'is_high_risk'
        ]

class ChurnModelMetricsSerializer(serializers.ModelSerializer):
    """Serializer for ChurnModelMetrics model"""
    
    class Meta:
        model = ChurnModelMetrics
        fields = [
            'id', 'model_version', 'training_date', 'auc_score', 'precision',
            'recall', 'f1_score', 'total_customers', 'high_risk_customers',
            'predicted_churn_rate', 'feature_importance', 'config', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class CustomerRetentionActionSerializer(serializers.ModelSerializer):
    """Serializer for CustomerRetentionAction model"""
    
    executed_by_name = serializers.CharField(source='executed_by.username', read_only=True)
    
    class Meta:
        model = CustomerRetentionAction
        fields = [
            'id', 'customer_id', 'action_type', 'action_description', 'cost',
            'expected_revenue_impact', 'planned_date', 'executed_date',
            'executed_by', 'executed_by_name', 'result', 'actual_revenue_impact',
            'notes', 'churn_prediction', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class ChurnAlertSerializer(serializers.ModelSerializer):
    """Serializer for ChurnAlert model"""
    
    read_by_name = serializers.CharField(source='read_by.username', read_only=True)
    resolved_by_name = serializers.CharField(source='resolved_by.username', read_only=True)
    
    class Meta:
        model = ChurnAlert
        fields = [
            'id', 'customer_id', 'alert_type', 'severity', 'title', 'message',
            'churn_probability', 'risk_segment', 'is_read', 'is_resolved',
            'read_by', 'read_by_name', 'read_at', 'resolved_by', 'resolved_by_name',
            'resolved_at', 'churn_prediction', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class ChurnPredictionRequestSerializer(serializers.Serializer):
    """Serializer for churn prediction requests"""
    
    customer_ids = serializers.ListField(
        child=serializers.CharField(),
        help_text="List of customer IDs to predict churn for"
    )
    as_of_date = serializers.DateField(
        required=False,
        help_text="Date to base predictions on (defaults to today)"
    )
    include_recommendations = serializers.BooleanField(
        default=True,
        help_text="Whether to include retention recommendations"
    )

class BatchPredictionRequestSerializer(serializers.Serializer):
    """Serializer for batch prediction requests"""
    
    file = serializers.FileField(
        help_text="CSV file containing customer data"
    )
    as_of_date = serializers.DateField(
        required=False,
        help_text="Date to base predictions on (defaults to today)"
    )
    model_version = serializers.CharField(
        required=False,
        help_text="Specific model version to use"
    )

class ModelRetrainRequestSerializer(serializers.Serializer):
    """Serializer for model retraining requests"""
    
    data_path = serializers.CharField(
        help_text="Path to training data file"
    )
    as_of_date = serializers.DateField(
        required=False,
        help_text="Date to base training on (defaults to today)"
    )
    model_version = serializers.CharField(
        required=False,
        help_text="Version name for the new model"
    )
    config_overrides = serializers.JSONField(
        required=False,
        help_text="Configuration overrides for training"
    )

class ChurnDashboardSerializer(serializers.Serializer):
    """Serializer for churn dashboard data"""
    
    total_customers = serializers.IntegerField()
    high_risk_customers = serializers.IntegerField()
    medium_risk_customers = serializers.IntegerField()
    low_risk_customers = serializers.IntegerField()
    average_churn_probability = serializers.FloatField()
    total_potential_revenue_at_risk = serializers.DecimalField(max_digits=15, decimal_places=2)
    recent_predictions = ChurnPredictionListSerializer(many=True)
    risk_distribution = serializers.DictField()
    top_risk_factors = serializers.ListField()
    model_performance = ChurnModelMetricsSerializer()

class RetentionActionRequestSerializer(serializers.Serializer):
    """Serializer for creating retention actions"""
    
    customer_id = serializers.CharField()
    action_type = serializers.ChoiceField(choices=CustomerRetentionAction.ACTION_TYPES)
    action_description = serializers.CharField()
    cost = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    expected_revenue_impact = serializers.DecimalField(max_digits=15, decimal_places=2, required=False)
    planned_date = serializers.DateField()
    notes = serializers.CharField(required=False)

class AlertUpdateSerializer(serializers.Serializer):
    """Serializer for updating alert status"""
    
    is_read = serializers.BooleanField(required=False)
    is_resolved = serializers.BooleanField(required=False)
    notes = serializers.CharField(required=False)

