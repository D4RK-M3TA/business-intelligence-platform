from django.urls import path
from . import views
from . import enhanced_views

app_name = 'chatbot'

urlpatterns = [
    # Chat sessions
    path('sessions/', views.ChatSessionListView.as_view(), name='session-list'),
    path('sessions/<uuid:pk>/', views.ChatSessionDetailView.as_view(), name='session-detail'),
    path('sessions/<uuid:pk>/messages/', views.ChatMessageListView.as_view(), name='session-messages'),
    
    # Chat messages
    path('messages/', views.ChatMessageListView.as_view(), name='message-list'),
    path('messages/<uuid:pk>/', views.ChatMessageDetailView.as_view(), name='message-detail'),
    
    # Intents
    path('intents/', views.IntentListView.as_view(), name='intent-list'),
    path('intents/<uuid:pk>/', views.IntentDetailView.as_view(), name='intent-detail'),
    
    # Entities
    path('entities/', views.EntityListView.as_view(), name='entity-list'),
    path('entities/<uuid:pk>/', views.EntityDetailView.as_view(), name='entity-detail'),
    
    # Query templates
    path('queries/', views.QueryTemplateListView.as_view(), name='query-list'),
    path('queries/<uuid:pk>/', views.QueryTemplateDetailView.as_view(), name='query-detail'),
    
    # Conversation flows
    path('flows/', views.ConversationFlowListView.as_view(), name='flow-list'),
    path('flows/<uuid:pk>/', views.ConversationFlowDetailView.as_view(), name='flow-detail'),
    
    # Chatbot configuration
    path('config/', views.ChatbotConfigurationView.as_view(), name='config'),
    
    # Training data
    path('training/', views.ChatbotTrainingDataListView.as_view(), name='training-list'),
    path('training/<uuid:pk>/', views.ChatbotTrainingDataDetailView.as_view(), name='training-detail'),
    
    # Analytics
    path('analytics/', views.ChatbotAnalyticsListView.as_view(), name='analytics-list'),
    path('analytics/<uuid:pk>/', views.ChatbotAnalyticsDetailView.as_view(), name='analytics-detail'),
    
    # Real-time chat endpoints
    path('chat/', views.ChatView.as_view(), name='chat'),
    path('chat/stream/', views.ChatStreamView.as_view(), name='chat-stream'),
    
    # Enhanced NLQ endpoints
    path('chat/enhanced/', enhanced_views.EnhancedChatView.as_view(), name='enhanced-chat'),
    path('nlq/parse/', enhanced_views.NLQParserView.as_view(), name='nlq-parse'),
    path('nlq/build/', enhanced_views.QueryBuilderView.as_view(), name='nlq-build'),
    path('visualization/', enhanced_views.VisualizationView.as_view(), name='visualization'),
    path('report/download/', enhanced_views.ReportDownloadView.as_view(), name='report-download'),
    path('data/validate/', enhanced_views.DataValidationView.as_view(), name='data-validate'),
    path('nlq/examples/', enhanced_views.NLQExamplesView.as_view(), name='nlq-examples'),
    
    # Legacy query endpoints
    path('query/', views.QueryView.as_view(), name='query'),
    path('query/kpi/', views.KPIQueryView.as_view(), name='kpi-query'),
    path('query/forecast/', views.ForecastQueryView.as_view(), name='forecast-query'),
    path('query/report/', views.ReportQueryView.as_view(), name='report-query'),
] 