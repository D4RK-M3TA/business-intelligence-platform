from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
import logging
from datetime import datetime
from .models import (
    ChatSession, ChatMessage, Intent, Entity, QueryTemplate, ConversationFlow,
    ChatbotConfiguration, ChatbotTrainingData, ChatbotAnalytics, ChatAudit
)
from .serializers import (
    ChatSessionSerializer, ChatMessageSerializer, IntentSerializer, EntitySerializer,
    QueryTemplateSerializer, ConversationFlowSerializer, ChatbotConfigurationSerializer,
    ChatbotTrainingDataSerializer, ChatbotAnalyticsSerializer
)
from .services import BIChatbotService

logger = logging.getLogger(__name__)

# Chat Session Views
class ChatSessionListView(ListAPIView):
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    permission_classes = [permissions.IsAuthenticated]


class ChatSessionDetailView(RetrieveAPIView):
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    permission_classes = [permissions.IsAuthenticated]


# Chat Message Views
class ChatMessageListView(ListAPIView):
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        session_id = self.kwargs.get('pk')
        if session_id:
            return ChatMessage.objects.filter(session_id=session_id)
        return ChatMessage.objects.all()


class ChatMessageDetailView(RetrieveAPIView):
    queryset = ChatMessage.objects.all()
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.IsAuthenticated]


# Intent Views
class IntentListView(ListAPIView):
    queryset = Intent.objects.all()
    serializer_class = IntentSerializer
    permission_classes = [permissions.IsAuthenticated]


class IntentDetailView(RetrieveAPIView):
    queryset = Intent.objects.all()
    serializer_class = IntentSerializer
    permission_classes = [permissions.IsAuthenticated]


# Entity Views
class EntityListView(ListAPIView):
    queryset = Entity.objects.all()
    serializer_class = EntitySerializer
    permission_classes = [permissions.IsAuthenticated]


class EntityDetailView(RetrieveAPIView):
    queryset = Entity.objects.all()
    serializer_class = EntitySerializer
    permission_classes = [permissions.IsAuthenticated]


# Query Template Views
class QueryTemplateListView(ListAPIView):
    queryset = QueryTemplate.objects.all()
    serializer_class = QueryTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class QueryTemplateDetailView(RetrieveAPIView):
    queryset = QueryTemplate.objects.all()
    serializer_class = QueryTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


# Conversation Flow Views
class ConversationFlowListView(ListAPIView):
    queryset = ConversationFlow.objects.all()
    serializer_class = ConversationFlowSerializer
    permission_classes = [permissions.IsAuthenticated]


class ConversationFlowDetailView(RetrieveAPIView):
    queryset = ConversationFlow.objects.all()
    serializer_class = ConversationFlowSerializer
    permission_classes = [permissions.IsAuthenticated]


# Chatbot Configuration Views
class ChatbotConfigurationView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'config': {}})
    
    def put(self, request):
        return Response({'status': 'configuration updated'})


# Training Data Views
class ChatbotTrainingDataListView(ListAPIView):
    queryset = ChatbotTrainingData.objects.all()
    serializer_class = ChatbotTrainingDataSerializer
    permission_classes = [permissions.IsAuthenticated]


class ChatbotTrainingDataDetailView(RetrieveAPIView):
    queryset = ChatbotTrainingData.objects.all()
    serializer_class = ChatbotTrainingDataSerializer
    permission_classes = [permissions.IsAuthenticated]


# Analytics Views
class ChatbotAnalyticsListView(ListAPIView):
    queryset = ChatbotAnalytics.objects.all()
    serializer_class = ChatbotAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


class ChatbotAnalyticsDetailView(RetrieveAPIView):
    queryset = ChatbotAnalytics.objects.all()
    serializer_class = ChatbotAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


# Real-time Chat Views
class ChatView(APIView):
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access for testing
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.chatbot_service = BIChatbotService()
    
    def post(self, request):
        """Main chat endpoint - processes user queries and returns responses"""
        try:
            # Extract request data
            data = request.data
            user_id = str(request.user.id)
            session_id = data.get('session_id', f'session_{user_id}_{int(datetime.now().timestamp())}')
            message = data.get('message', '').strip()
            
            if not message:
                return Response({
                    'error': 'Message is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get user role for RBAC
            user_role = getattr(request.user, 'role', 'User')
            
            # Get client information for audit
            ip_address = self._get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            
            # Process query through chatbot service
            response_data = self.chatbot_service.process_query(
                user_id=user_id,
                session_id=session_id,
                message=message,
                user_role=user_role,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            # Return response in required format (include visual assets for frontend)
            return Response({
                'reply': response_data['reply'],
                'sources': response_data.get('sources', []),
                'actions': response_data.get('actions', []),
                'model_version': response_data.get('model_version', '1.0'),
                'confidence': response_data.get('confidence', 0.0),
                'intent': response_data.get('intent', 'general'),
                'processing_time': response_data.get('processing_time', 0.0),
                # pass-through rich content when present
                'visualizations': response_data.get('visualizations', []),
                'tables': response_data.get('tables', []),
                'kpis': response_data.get('kpis', {})
            })
            
        except Exception as e:
            logger.error(f"Error in chat endpoint: {e}")
            return Response({
                'error': 'Internal server error',
                'reply': 'I encountered an error processing your request. Please try again.',
                'sources': [],
                'actions': [],
                'model_version': '1.0',
                'confidence': 0.0
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class ChatStreamView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        """Streaming chat endpoint for real-time responses"""
        try:
            data = request.data
            message = data.get('message', '').strip()
            
            if not message:
                return Response({
                    'error': 'Message is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # For now, return the same response as regular chat
            # In a real implementation, this would stream the response
            chat_view = ChatView()
            return chat_view.post(request)
            
        except Exception as e:
            logger.error(f"Error in chat stream endpoint: {e}")
            return Response({
                'error': 'Internal server error'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Query Views
class QueryView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'query_result': {}})


class KPIQueryView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'kpi_data': {}})


class ForecastQueryView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'forecast_data': {}})


class ReportQueryView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'report_data': {}})


# ViewSets for the router
class ChatSessionViewSet(viewsets.ModelViewSet):
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    permission_classes = [permissions.IsAuthenticated]


class ChatMessageViewSet(viewsets.ModelViewSet):
    queryset = ChatMessage.objects.all()
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.IsAuthenticated]


class IntentViewSet(viewsets.ModelViewSet):
    queryset = Intent.objects.all()
    serializer_class = IntentSerializer
    permission_classes = [permissions.IsAuthenticated]


class EntityViewSet(viewsets.ModelViewSet):
    queryset = Entity.objects.all()
    serializer_class = EntitySerializer
    permission_classes = [permissions.IsAuthenticated]


class QueryTemplateViewSet(viewsets.ModelViewSet):
    queryset = QueryTemplate.objects.all()
    serializer_class = QueryTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class ConversationFlowViewSet(viewsets.ModelViewSet):
    queryset = ConversationFlow.objects.all()
    serializer_class = ConversationFlowSerializer
    permission_classes = [permissions.IsAuthenticated]


class ChatbotConfigurationViewSet(viewsets.ModelViewSet):
    queryset = ChatbotConfiguration.objects.all()
    serializer_class = ChatbotConfigurationSerializer
    permission_classes = [permissions.IsAuthenticated]


class ChatbotTrainingDataViewSet(viewsets.ModelViewSet):
    queryset = ChatbotTrainingData.objects.all()
    serializer_class = ChatbotTrainingDataSerializer
    permission_classes = [permissions.IsAuthenticated]


class ChatbotAnalyticsViewSet(viewsets.ModelViewSet):
    queryset = ChatbotAnalytics.objects.all()
    serializer_class = ChatbotAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]

