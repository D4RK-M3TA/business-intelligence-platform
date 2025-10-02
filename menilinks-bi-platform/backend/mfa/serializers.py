from rest_framework import serializers
from .models import MFADevice, BackupCode, MFASettings


class MFADeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = MFADevice
        fields = '__all__'


class BackupCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BackupCode
        fields = '__all__'


class MFASettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = MFASettings
        fields = '__all__' 