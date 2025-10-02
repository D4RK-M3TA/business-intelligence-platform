from rest_framework import serializers
from .models import MLModel, Prediction, ModelTrainingJob


class MLModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModel
        fields = '__all__'


class PredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prediction
        fields = '__all__'


class ModelTrainingJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModelTrainingJob
        fields = '__all__' 