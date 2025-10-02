from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid


class ChatSession(models.Model):
    """Chat session for user conversations"""
    SESSION_STATUS = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    
    # Session information
    session_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=SESSION_STATUS, default='active')
    
    # Context
    context_data = models.JSONField(default=dict, help_text="Session context and user preferences")
    last_activity = models.DateTimeField(auto_now=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'chat_sessions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Session {self.session_id} - {self.user.username}"


class ChatMessage(models.Model):
    """Individual messages in a chat session"""
    MESSAGE_TYPES = [
        ('user', 'User Message'),
        ('bot', 'Bot Response'),
        ('system', 'System Message'),
        ('error', 'Error Message'),
    ]
    
    CONTENT_TYPES = [
        ('text', 'Text'),
        ('chart', 'Chart'),
        ('table', 'Table'),
        ('metric', 'Metric'),
        ('file', 'File'),
        ('link', 'Link'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    
    # Message content
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES, default='text')
    content = models.TextField()
    
    # Rich content
    chart_data = models.JSONField(null=True, blank=True, help_text="Chart configuration and data")
    table_data = models.JSONField(null=True, blank=True, help_text="Table data")
    metric_data = models.JSONField(null=True, blank=True, help_text="Metric display data")
    
    # Intent and entities
    detected_intent = models.CharField(max_length=100, blank=True)
    entities = models.JSONField(default=list, help_text="Extracted entities from the message")
    confidence_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    
    # Processing information
    processing_time = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True, help_text="Response time in seconds")
    model_used = models.CharField(max_length=100, blank=True, help_text="AI model used for processing")
    
    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    is_helpful = models.BooleanField(null=True, blank=True, help_text="User feedback on response helpfulness")
    
    class Meta:
        db_table = 'chat_messages'
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.get_message_type_display()}: {self.content[:50]}..."


class Intent(models.Model):
    """Chatbot intents for understanding user queries"""
    INTENT_CATEGORIES = [
        ('kpi', 'KPI Queries'),
        ('forecast', 'Forecasting'),
        ('report', 'Reporting'),
        ('data', 'Data Queries'),
        ('analysis', 'Analysis'),
        ('help', 'Help'),
        ('general', 'General'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=INTENT_CATEGORIES)
    
    # Training data
    training_phrases = models.JSONField(default=list, help_text="Example phrases for training")
    response_templates = models.JSONField(default=list, help_text="Response templates")
    
    # Configuration
    requires_authentication = models.BooleanField(default=True)
    allowed_roles = models.JSONField(default=list, help_text="Roles that can use this intent")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'chatbot_intents'
    
    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class Entity(models.Model):
    """Entities that can be extracted from user messages"""
    ENTITY_TYPES = [
        ('kpi', 'KPI'),
        ('date', 'Date'),
        ('time_period', 'Time Period'),
        ('metric', 'Metric'),
        ('department', 'Department'),
        ('location', 'Location'),
        ('product', 'Product'),
        ('customer', 'Customer'),
        ('number', 'Number'),
        ('currency', 'Currency'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    entity_type = models.CharField(max_length=20, choices=ENTITY_TYPES)
    
    # Entity configuration
    synonyms = models.JSONField(default=list, help_text="Synonyms for this entity")
    patterns = models.JSONField(default=list, help_text="Regex patterns for extraction")
    validation_rules = models.JSONField(default=dict, help_text="Validation rules for extracted values")
    
    # Data mapping
    data_source = models.CharField(max_length=100, blank=True, help_text="Associated data source")
    field_mapping = models.CharField(max_length=100, blank=True, help_text="Database field mapping")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'chatbot_entities'
    
    def __str__(self):
        return f"{self.name} ({self.get_entity_type_display()})"


class QueryTemplate(models.Model):
    """Templates for common data queries"""
    QUERY_TYPES = [
        ('kpi', 'KPI Query'),
        ('forecast', 'Forecast Query'),
        ('trend', 'Trend Analysis'),
        ('comparison', 'Comparison Query'),
        ('summary', 'Summary Query'),
        ('detail', 'Detail Query'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    query_type = models.CharField(max_length=20, choices=QUERY_TYPES)
    
    # Query configuration
    sql_template = models.TextField(help_text="SQL template with placeholders")
    parameters = models.JSONField(default=list, help_text="Required parameters")
    default_values = models.JSONField(default=dict, help_text="Default parameter values")
    
    # Output configuration
    output_format = models.CharField(max_length=20, default='table', help_text="Output format")
    chart_type = models.CharField(max_length=20, blank=True, help_text="Chart type if applicable")
    
    # Access control
    requires_authentication = models.BooleanField(default=True)
    allowed_roles = models.JSONField(default=list)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'query_templates'
    
    def __str__(self):
        return f"{self.name} ({self.get_query_type_display()})"


class ConversationFlow(models.Model):
    """Conversation flow definitions for multi-turn conversations"""
    FLOW_TYPES = [
        ('kpi_exploration', 'KPI Exploration'),
        ('forecast_creation', 'Forecast Creation'),
        ('report_generation', 'Report Generation'),
        ('data_analysis', 'Data Analysis'),
        ('troubleshooting', 'Troubleshooting'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    flow_type = models.CharField(max_length=20, choices=FLOW_TYPES)
    
    # Flow configuration
    flow_steps = models.JSONField(default=list, help_text="Flow steps and transitions")
    entry_points = models.JSONField(default=list, help_text="Entry point intents")
    exit_conditions = models.JSONField(default=list, help_text="Exit conditions")
    
    # Context management
    context_variables = models.JSONField(default=list, help_text="Variables to maintain across steps")
    validation_rules = models.JSONField(default=dict, help_text="Validation rules for flow")
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'conversation_flows'
    
    def __str__(self):
        return f"{self.name} ({self.get_flow_type_display()})"


class ChatbotConfiguration(models.Model):
    """Global chatbot configuration"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, default='Default Configuration')
    
    # AI Model Configuration
    model_provider = models.CharField(max_length=50, default='openai', help_text="AI model provider")
    model_name = models.CharField(max_length=100, default='gpt-3.5-turbo', help_text="Model name")
    api_key = models.CharField(max_length=255, blank=True, help_text="API key (encrypted)")
    
    # Response Configuration
    max_response_length = models.IntegerField(default=1000, help_text="Maximum response length")
    temperature = models.DecimalField(max_digits=3, decimal_places=2, default=0.7, help_text="Response creativity")
    max_tokens = models.IntegerField(default=500, help_text="Maximum tokens per response")
    
    # Session Configuration
    session_timeout = models.IntegerField(default=3600, help_text="Session timeout in seconds")
    max_messages_per_session = models.IntegerField(default=100, help_text="Maximum messages per session")
    
    # Security Configuration
    enable_rate_limiting = models.BooleanField(default=True)
    rate_limit_per_minute = models.IntegerField(default=60, help_text="Requests per minute per user")
    
    # Features Configuration
    enable_voice = models.BooleanField(default=False)
    enable_file_upload = models.BooleanField(default=True)
    enable_charts = models.BooleanField(default=True)
    enable_export = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'chatbot_configurations'
        verbose_name = 'Chatbot Configuration'
        verbose_name_plural = 'Chatbot Configurations'
    
    def __str__(self):
        return self.name


class ChatbotTrainingData(models.Model):
    """Training data for improving chatbot responses"""
    DATA_TYPES = [
        ('intent', 'Intent Training'),
        ('entity', 'Entity Training'),
        ('response', 'Response Training'),
        ('feedback', 'User Feedback'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    data_type = models.CharField(max_length=20, choices=DATA_TYPES)
    
    # Training data
    input_text = models.TextField()
    expected_output = models.TextField()
    context = models.JSONField(default=dict, help_text="Context for the training example")
    
    # Quality metrics
    confidence_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    accuracy_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    
    # Usage tracking
    usage_count = models.IntegerField(default=0, help_text="Number of times this data was used")
    last_used = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'chatbot_training_data'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_data_type_display()}: {self.input_text[:50]}..."


class ChatbotAnalytics(models.Model):
    """Analytics for chatbot performance and usage"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    
    # Usage metrics
    total_sessions = models.IntegerField(default=0)
    total_messages = models.IntegerField(default=0)
    unique_users = models.IntegerField(default=0)
    
    # Performance metrics
    average_response_time = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True)
    success_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    user_satisfaction = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    
    # Intent metrics
    most_common_intents = models.JSONField(default=list, help_text="Most common intents")
    intent_success_rates = models.JSONField(default=dict, help_text="Success rates by intent")
    
    # Error metrics
    error_count = models.IntegerField(default=0)
    error_types = models.JSONField(default=dict, help_text="Error types and counts")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'chatbot_analytics'
        ordering = ['-date']
        unique_together = ['date']
    
    def __str__(self):
        return f"Analytics for {self.date}"


class ChatAudit(models.Model):
    """Audit log for all chatbot interactions - required for compliance"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # User information
    user_id = models.CharField(max_length=100, help_text="Authenticated user ID")
    user_role = models.CharField(max_length=50, blank=True, help_text="User role for RBAC")
    
    # Session information
    session_id = models.CharField(max_length=100, blank=True, help_text="Chat session ID")
    
    # Query and response
    query_text = models.TextField(help_text="Original user query")
    response_text = models.TextField(help_text="Chatbot response")
    
    # Model information
    model_version = models.CharField(max_length=50, blank=True, help_text="ML model version used")
    confidence = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, help_text="Model confidence score")
    
    # Intent and sources
    detected_intent = models.CharField(max_length=100, blank=True, help_text="Detected user intent")
    data_sources = models.JSONField(default=list, help_text="API endpoints and data sources used")
    
    # Processing information
    processing_time = models.DecimalField(max_digits=5, decimal_places=3, null=True, blank=True, help_text="Response time in seconds")
    api_calls = models.JSONField(default=list, help_text="API calls made during processing")
    
    # Error tracking
    error_occurred = models.BooleanField(default=False)
    error_message = models.TextField(blank=True, help_text="Error message if any")
    
    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    class Meta:
        db_table = 'chat_audit'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user_id', 'timestamp']),
            models.Index(fields=['session_id', 'timestamp']),
            models.Index(fields=['detected_intent', 'timestamp']),
        ]
    
    def __str__(self):
        return f"Chat Audit - {self.user_id} - {self.timestamp}"
