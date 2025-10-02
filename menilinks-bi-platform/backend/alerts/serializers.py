"""
Serializers for alert models
"""
from rest_framework import serializers
from .models import (
    Alert, AlertRule, AlertNotification, AlertDelivery, AlertEscalation,
    AlertSuppression, AlertTemplate, AlertAnalytics, AlertDashboard
)
from django.contrib.auth.models import User


class AlertSerializer(serializers.ModelSerializer):
    """Serializer for Alert model"""
    
    acknowledged_by_name = serializers.SerializerMethodField()
    resolved_by_name = serializers.SerializerMethodField()
    category = serializers.SerializerMethodField()
    source = serializers.SerializerMethodField()
    triggered_at_formatted = serializers.SerializerMethodField()
    acknowledged_at_formatted = serializers.SerializerMethodField()
    resolved_at_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = Alert
        fields = [
            'id', 'title', 'message', 'severity', 'status',
            'triggered_value', 'expected_value', 'deviation_percentage',
            'context_data', 'related_records',
            'acknowledged_by', 'acknowledged_by_name', 'acknowledged_at', 'acknowledged_at_formatted',
            'resolved_by', 'resolved_by_name', 'resolved_at', 'resolved_at_formatted',
            'triggered_at', 'triggered_at_formatted', 'expires_at',
            'created_at', 'notes',
            'category', 'source'
        ]
        read_only_fields = ['id', 'triggered_at', 'created_at']
    
    def get_acknowledged_by_name(self, obj):
        return obj.acknowledged_by.get_full_name() if obj.acknowledged_by else None
    
    def get_resolved_by_name(self, obj):
        return obj.resolved_by.get_full_name() if obj.resolved_by else None
    
    def get_category(self, obj):
        return obj.context_data.get('category', 'General') if obj.context_data else 'General'
    
    def get_source(self, obj):
        return obj.context_data.get('source', 'System') if obj.context_data else 'System'
    
    def get_triggered_at_formatted(self, obj):
        from django.utils import timezone
        return timezone.localtime(obj.triggered_at).strftime('%Y-%m-%d %H:%M:%S') if obj.triggered_at else None
    
    def get_acknowledged_at_formatted(self, obj):
        from django.utils import timezone
        return timezone.localtime(obj.acknowledged_at).strftime('%Y-%m-%d %H:%M:%S') if obj.acknowledged_at else None
    
    def get_resolved_at_formatted(self, obj):
        from django.utils import timezone
        return timezone.localtime(obj.resolved_at).strftime('%Y-%m-%d %H:%M:%S') if obj.resolved_at else None


class AlertRuleSerializer(serializers.ModelSerializer):
    """Serializer for AlertRule model"""
    
    created_by_name = serializers.SerializerMethodField()
    updated_by_name = serializers.SerializerMethodField()
    trigger_count = serializers.SerializerMethodField()
    last_triggered_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = AlertRule
        fields = [
            'id', 'name', 'description', 'alert_type', 'severity',
            'data_source', 'field_name', 'condition_type',
            'threshold_value', 'threshold_value_2', 'custom_condition',
            'time_window', 'evaluation_frequency', 'is_enabled',
            'created_by', 'created_by_name', 'created_at',
            'updated_by', 'updated_by_name', 'updated_at',
            'trigger_count', 'last_triggered', 'last_triggered_formatted'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_created_by_name(self, obj):
        return obj.created_by.get_full_name() if obj.created_by else None
    
    def get_updated_by_name(self, obj):
        return obj.updated_by.get_full_name() if obj.updated_by else None
    
    def get_trigger_count(self, obj):
        return obj.alerts.count()
    
    def get_last_triggered_formatted(self, obj):
        from django.utils import timezone
        return timezone.localtime(obj.last_triggered).strftime('%Y-%m-%d %H:%M:%S') if obj.last_triggered else None


class AlertNotificationSerializer(serializers.ModelSerializer):
    """Serializer for AlertNotification model"""
    
    created_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = AlertNotification
        fields = [
            'id', 'name', 'notification_type', 'recipients', 'template',
            'configuration', 'delay_minutes', 'retry_count', 'retry_interval',
            'is_active', 'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_created_by_name(self, obj):
        return obj.created_by.get_full_name() if obj.created_by else None


class AlertSummarySerializer(serializers.Serializer):
    """Serializer for alert summary data"""
    
    total_active = serializers.IntegerField()
    total_acknowledged = serializers.IntegerField()
    total_resolved = serializers.IntegerField()
    critical_count = serializers.IntegerField()
    high_count = serializers.IntegerField()
    warning_count = serializers.IntegerField()
    medium_count = serializers.IntegerField()
    info_count = serializers.IntegerField()
    unacknowledged_count = serializers.IntegerField()
    by_category = serializers.DictField()
    by_severity = serializers.DictField()
    recent_alerts = AlertSerializer(many=True)


class AlertDeliverySerializer(serializers.ModelSerializer):
    """Serializer for AlertDelivery model"""
    
    class Meta:
        model = AlertDelivery
        fields = '__all__'


class AlertEscalationSerializer(serializers.ModelSerializer):
    """Serializer for AlertEscalation model"""
    
    class Meta:
        model = AlertEscalation
        fields = '__all__'


class AlertSuppressionSerializer(serializers.ModelSerializer):
    """Serializer for AlertSuppression model"""
    
    class Meta:
        model = AlertSuppression
        fields = '__all__'


class AlertTemplateSerializer(serializers.ModelSerializer):
    """Serializer for AlertTemplate model"""
    
    class Meta:
        model = AlertTemplate
        fields = '__all__'


class AlertAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer for AlertAnalytics model"""
    
    class Meta:
        model = AlertAnalytics
        fields = '__all__'


class AlertDashboardSerializer(serializers.ModelSerializer):
    """Serializer for AlertDashboard model"""
    
    class Meta:
        model = AlertDashboard
        fields = '__all__'