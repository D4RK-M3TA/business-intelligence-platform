from rest_framework import serializers
from .models import (
    ReportTemplate, ReportSection, ReportParameter, ScheduledReport, 
    GeneratedReport, ReportDelivery, ReportAnalytics, ReportArchive, ReportExport
)


class ReportTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportTemplate
        fields = '__all__'


class ReportSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportSection
        fields = '__all__'


class ReportParameterSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportParameter
        fields = '__all__'


class ScheduledReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduledReport
        fields = '__all__'


class GeneratedReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = GeneratedReport
        fields = '__all__'


class ReportDeliverySerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportDelivery
        fields = '__all__'


class ReportAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportAnalytics
        fields = '__all__'


class ReportArchiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportArchive
        fields = '__all__'


class ReportExportSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportExport
        fields = '__all__' 