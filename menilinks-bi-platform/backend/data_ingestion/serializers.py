from rest_framework import serializers
from .models import (
    DataSource, WeighbridgeLog, CrushStatus, Expense, 
    SalesData, DataUpload, DataValidationRule
)


class DataSourceSerializer(serializers.ModelSerializer):
    """
    Serializer for DataSource model
    """
    class Meta:
        model = DataSource
        fields = '__all__'


class WeighbridgeLogSerializer(serializers.ModelSerializer):
    """
    Serializer for WeighbridgeLog model
    """
    class Meta:
        model = WeighbridgeLog
        fields = '__all__'


class CrushStatusSerializer(serializers.ModelSerializer):
    """
    Serializer for CrushStatus model
    """
    class Meta:
        model = CrushStatus
        fields = '__all__'


class ExpenseSerializer(serializers.ModelSerializer):
    """
    Serializer for Expense model
    """
    class Meta:
        model = Expense
        fields = '__all__'


class SalesDataSerializer(serializers.ModelSerializer):
    """
    Serializer for SalesData model
    """
    class Meta:
        model = SalesData
        fields = '__all__'


class DataUploadSerializer(serializers.ModelSerializer):
    """
    Serializer for DataUpload model
    """
    class Meta:
        model = DataUpload
        fields = '__all__'


class DataValidationRuleSerializer(serializers.ModelSerializer):
    """
    Serializer for DataValidationRule model
    """
    class Meta:
        model = DataValidationRule
        fields = '__all__' 