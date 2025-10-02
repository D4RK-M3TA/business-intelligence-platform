from rest_framework import serializers
from .models import (
    ChatSession, ChatMessage, Intent, Entity, QueryTemplate, ConversationFlow,
    ChatbotConfiguration, ChatbotTrainingData, ChatbotAnalytics, ChatAudit
)


class ChatSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatSession
        fields = '__all__'


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = '__all__'


class IntentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Intent
        fields = '__all__'


class EntitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Entity
        fields = '__all__'


class QueryTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = QueryTemplate
        fields = '__all__'


class ConversationFlowSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConversationFlow
        fields = '__all__'


class ChatbotConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatbotConfiguration
        fields = '__all__'


class ChatbotTrainingDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatbotTrainingData
        fields = '__all__'


class ChatbotAnalyticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatbotAnalytics
        fields = '__all__'


class ChatAuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatAudit
        fields = '__all__' 