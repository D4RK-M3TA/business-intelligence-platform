from rest_framework import serializers
from .models import (
    Dashboard, Widget, DashboardWidget, KPI, Alert, AlertInstance, 
    Report, ReportInstance
)


class DashboardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dashboard
        fields = '__all__'


class WidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Widget
        fields = '__all__'


class DashboardWidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardWidget
        fields = '__all__'


class KPISerializer(serializers.ModelSerializer):
    class Meta:
        model = KPI
        fields = '__all__'


class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = '__all__'


class AlertInstanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = AlertInstance
        fields = '__all__'


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = '__all__'


class ReportInstanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportInstance
        fields = '__all__' 