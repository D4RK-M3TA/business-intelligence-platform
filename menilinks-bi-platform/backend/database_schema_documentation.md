# Menilinks BI Platform Database Schema Documentation

## Overview
This document describes the complete database schema for the Menilinks BI Platform backend. The system uses Django ORM with SQLite as the default database, but is designed to work with PostgreSQL and other databases.

## Database Configuration
- **Default Database**: SQLite (`db.sqlite3`)
- **ORM**: Django ORM
- **Migration System**: Django Migrations
- **Backup Strategy**: Automated daily backups

## Core Tables

### Authentication & User Management

#### `auth_user`
Django's built-in user authentication table
- `id`: Primary key
- `username`: Unique username
- `email`: User email
- `password`: Hashed password
- `first_name`, `last_name`: User names
- `is_active`, `is_staff`, `is_superuser`: Permission flags
- `date_joined`, `last_login`: Timestamps

#### `accounts_user_profile`
Extended user profile information
- `user_id`: Foreign key to auth_user
- `phone_number`: Contact number
- `department`: User's department
- `employee_id`: Employee identifier
- `avatar`: Profile picture
- `preferences`: JSON field for user preferences

### Chatbot System

#### `chat_sessions`
Chat session management
- `id`: UUID primary key
- `user_id`: Foreign key to auth_user
- `session_id`: Unique session identifier
- `status`: Session status (active, paused, completed, archived)
- `context_data`: JSON field for session context
- `last_activity`: Last activity timestamp
- `created_at`, `ended_at`: Session timestamps

#### `chat_messages`
Individual chat messages
- `id`: UUID primary key
- `session_id`: Foreign key to chat_sessions
- `message_type`: Type (user, bot, system, error)
- `content_type`: Content type (text, chart, table, metric, file, link)
- `content`: Message content
- `chart_data`, `table_data`, `metric_data`: Rich content JSON
- `detected_intent`: Detected user intent
- `entities`: Extracted entities JSON
- `confidence_score`: Model confidence
- `processing_time`: Response time
- `model_used`: AI model identifier
- `timestamp`: Message timestamp
- `is_helpful`: User feedback

#### `chat_audit`
Comprehensive audit log for all chatbot interactions
- `id`: UUID primary key
- `user_id`: User identifier
- `user_role`: User role for RBAC
- `session_id`: Chat session ID
- `query_text`: Original user query
- `response_text`: Chatbot response
- `model_version`: ML model version
- `confidence`: Model confidence score
- `detected_intent`: Detected user intent
- `data_sources`: API endpoints used
- `processing_time`: Response time
- `api_calls`: API calls made
- `error_occurred`: Error flag
- `error_message`: Error details
- `timestamp`: Audit timestamp
- `ip_address`: User IP address
- `user_agent`: User agent string

#### `chatbot_intents`
Intent definitions for NLP processing
- `id`: UUID primary key
- `name`: Intent name
- `description`: Intent description
- `category`: Intent category (kpi, forecast, report, data, analysis, help, general)
- `training_phrases`: Example phrases JSON
- `response_templates`: Response templates JSON
- `requires_authentication`: Authentication requirement
- `allowed_roles`: Allowed user roles JSON
- `is_active`: Active status

#### `chatbot_entities`
Entity definitions for NLP extraction
- `id`: UUID primary key
- `name`: Entity name
- `description`: Entity description
- `entity_type`: Entity type (kpi, date, time_period, metric, department, location, product, customer, number, currency)
- `synonyms`: Entity synonyms JSON
- `patterns`: Regex patterns JSON
- `validation_rules`: Validation rules JSON
- `data_source`: Associated data source
- `field_mapping`: Database field mapping
- `is_active`: Active status

#### `chatbot_configurations`
Global chatbot configuration
- `id`: UUID primary key
- `name`: Configuration name
- `model_provider`: AI model provider
- `model_name`: Model name
- `api_key`: Encrypted API key
- `max_response_length`: Maximum response length
- `temperature`: Response creativity
- `max_tokens`: Maximum tokens per response
- `session_timeout`: Session timeout in seconds
- `max_messages_per_session`: Maximum messages per session
- `enable_rate_limiting`: Rate limiting flag
- `rate_limit_per_minute`: Requests per minute
- `enable_voice`: Voice feature flag
- `enable_file_upload`: File upload flag
- `enable_charts`: Charts feature flag
- `enable_export`: Export feature flag

#### `chatbot_analytics`
Chatbot performance analytics
- `id`: UUID primary key
- `date`: Analytics date
- `total_sessions`: Total chat sessions
- `total_messages`: Total messages
- `unique_users`: Unique users
- `average_response_time`: Average response time
- `success_rate`: Success rate percentage
- `user_satisfaction`: User satisfaction score
- `most_common_intents`: Most common intents JSON
- `intent_success_rates`: Success rates by intent JSON
- `error_count`: Error count
- `error_types`: Error types and counts JSON

### Data Ingestion & Management

#### `data_sources`
Data source definitions
- `id`: UUID primary key
- `name`: Source name
- `source_type`: Source type (weighbridge, crush, expense, sales, production, maintenance, quality)
- `description`: Source description
- `is_active`: Active status
- `created_at`, `updated_at`: Timestamps

#### `data_uploads`
Data upload records
- `id`: UUID primary key
- `source_id`: Foreign key to data_sources
- `file_name`: Uploaded file name
- `file_size`: File size in bytes
- `upload_status`: Upload status
- `validation_status`: Validation status
- `processed_records`: Number of processed records
- `error_records`: Number of error records
- `uploaded_by`: User who uploaded
- `uploaded_at`: Upload timestamp
- `processed_at`: Processing timestamp

#### `data_validation_rules`
Data validation rules
- `id`: UUID primary key
- `name`: Rule name
- `description`: Rule description
- `rule_type`: Rule type
- `rule_config`: Rule configuration JSON
- `is_active`: Active status
- `created_at`, `updated_at`: Timestamps

### Sales & Customer Management

#### `customers_customer`
Customer information
- `id`: UUID primary key
- `name`: Customer name
- `email`: Customer email
- `phone`: Contact phone
- `address`: Customer address
- `company_name`: Company name
- `industry`: Industry type
- `customer_type`: Customer type (prospect, active, inactive, vip)
- `status`: Customer status (active, inactive, suspended)
- `credit_limit`: Credit limit amount
- `payment_terms`: Payment terms
- `notes`: Additional notes
- `created_by`: User who created
- `created_at`, `updated_at`: Timestamps

#### `sales_data`
Sales and revenue data
- `id`: UUID primary key
- `date`: Sale date
- `product_type`: Product type (chrome_concentrate, chrome_ore, by_product)
- `quantity`: Quantity in tons
- `unit_price`: Price per ton
- `total_amount`: Total sale amount
- `currency`: Currency code
- `customer_name`: Customer name
- `customer_code`: Customer code
- `chrome_content`: Chrome content percentage
- `moisture_content`: Moisture content percentage
- `size_distribution`: Size distribution JSON
- `delivery_date`: Delivery date
- `delivery_method`: Delivery method
- `delivery_cost`: Delivery cost
- `contract_number`: Contract number
- `payment_terms`: Payment terms
- `created_by`: User who created
- `created_at`, `updated_at`: Timestamps

#### `sales_quotation`
Sales quotations
- `id`: UUID primary key
- `quotation_number`: Quotation number
- `customer_id`: Foreign key to customers_customer
- `quotation_date`: Quotation date
- `valid_until`: Validity period
- `total_amount`: Total amount
- `status`: Quotation status
- `created_by`: User who created
- `created_at`, `updated_at`: Timestamps

#### `sales_order`
Sales orders
- `id`: UUID primary key
- `order_number`: Order number
- `customer_id`: Foreign key to customers_customer
- `quotation_id`: Foreign key to sales_quotation
- `order_date`: Order date
- `delivery_date`: Expected delivery date
- `total_amount`: Total amount
- `status`: Order status
- `created_by`: User who created
- `created_at`, `updated_at`: Timestamps

#### `sales_invoice`
Sales invoices
- `id`: UUID primary key
- `invoice_number`: Invoice number
- `order_id`: Foreign key to sales_order
- `invoice_date`: Invoice date
- `due_date`: Payment due date
- `total_amount`: Total amount
- `status`: Invoice status
- `created_by`: User who created
- `created_at`, `updated_at`: Timestamps

### Project Management

#### `projects_project`
Project information
- `id`: UUID primary key
- `name`: Project name
- `description`: Project description
- `start_date`: Project start date
- `end_date`: Project end date
- `status`: Project status
- `budget`: Project budget
- `actual_cost`: Actual cost incurred
- `progress`: Project progress percentage
- `created_by`: User who created
- `created_at`, `updated_at`: Timestamps

#### `projects_task`
Project tasks
- `id`: UUID primary key
- `project_id`: Foreign key to projects_project
- `name`: Task name
- `description`: Task description
- `assigned_to`: Assigned user
- `start_date`: Task start date
- `due_date`: Task due date
- `status`: Task status
- `priority`: Task priority
- `progress`: Task progress percentage
- `created_at`, `updated_at`: Timestamps

#### `projects_expense`
Project expenses
- `id`: UUID primary key
- `project_id`: Foreign key to projects_project
- `description`: Expense description
- `amount`: Expense amount
- `expense_date`: Expense date
- `category`: Expense category
- `approved_by`: Approving user
- `created_at`, `updated_at`: Timestamps

### Machine Learning & Analytics

#### `ml_models_mlmodel`
Machine learning model metadata
- `id`: UUID primary key
- `name`: Model name
- `description`: Model description
- `model_type`: Model type (project_duration, project_cost, sales_forecast, anomaly_detection, cost_optimization)
- `algorithm`: Algorithm used (random_forest, xgboost, linear_regression, neural_network, isolation_forest)
- `version`: Model version
- `file_path`: Model file path
- `feature_columns`: Feature columns JSON
- `target_columns`: Target columns JSON
- `hyperparameters`: Model hyperparameters JSON
- `performance_metrics`: Performance metrics JSON
- `training_data_info`: Training data information JSON
- `status`: Model status (training, active, deprecated, failed)
- `is_active`: Active status
- `trained_at`: Training timestamp
- `created_at`, `updated_at`: Timestamps

#### `ml_models_prediction`
Model predictions
- `id`: UUID primary key
- `model_id`: Foreign key to ml_models_mlmodel
- `input_data`: Input data JSON
- `prediction_result`: Prediction result JSON
- `confidence_score`: Prediction confidence
- `prediction_date`: Prediction timestamp
- `created_at`: Creation timestamp

#### `ml_models_anomalydetection`
Anomaly detection results
- `id`: UUID primary key
- `data_point`: Data point identifier
- `anomaly_score`: Anomaly score
- `is_anomaly`: Anomaly flag
- `explanation`: Anomaly explanation
- `detected_at`: Detection timestamp
- `created_at`: Creation timestamp

#### `ml_models_whatifscenario`
What-if scenario analysis
- `id`: UUID primary key
- `scenario_name`: Scenario name
- `baseline_data`: Baseline data JSON
- `scenario_data`: Scenario data JSON
- `impact_analysis`: Impact analysis JSON
- `confidence_score`: Analysis confidence
- `created_by`: User who created
- `created_at`: Creation timestamp

### Reporting & Analytics

#### `report_analytics`
Report analytics data
- `id`: UUID primary key
- `report_name`: Report name
- `report_type`: Report type
- `data_period`: Data period
- `metrics`: Metrics JSON
- `generated_at`: Generation timestamp
- `created_by`: User who created

#### `alert_analytics`
Alert analytics
- `id`: UUID primary key
- `alert_type`: Alert type
- `alert_data`: Alert data JSON
- `triggered_at`: Trigger timestamp
- `resolved_at`: Resolution timestamp
- `status`: Alert status

## Indexes and Performance

### Primary Indexes
- All tables have UUID primary keys for scalability
- Foreign key relationships are properly indexed
- Composite indexes on frequently queried fields

### Performance Optimizations
- JSON fields for flexible data storage
- Proper indexing on date fields for time-based queries
- Partitioning strategy for large tables (future implementation)

## Data Integrity

### Constraints
- Foreign key constraints for referential integrity
- Check constraints for data validation
- Unique constraints where appropriate
- Not null constraints on required fields

### Validation Rules
- Data type validation
- Range validation for numeric fields
- Format validation for dates and emails
- Business rule validation through Django validators

## Backup and Recovery

### Backup Strategy
- Daily automated backups
- Point-in-time recovery capability
- Cross-region backup replication (for production)

### Recovery Procedures
- Automated recovery testing
- Documented recovery procedures
- Regular backup validation

## Security

### Data Protection
- Encrypted sensitive fields
- Audit logging for all changes
- Role-based access control (RBAC)
- Data masking for sensitive information

### Access Control
- User authentication required
- Session management
- API rate limiting
- IP whitelisting (configurable)

## Monitoring and Maintenance

### Performance Monitoring
- Query performance tracking
- Database size monitoring
- Connection pool monitoring
- Slow query identification

### Maintenance Tasks
- Regular index optimization
- Statistics updates
- Log rotation
- Data archival for old records

## Migration Strategy

### Version Control
- All schema changes through Django migrations
- Migration rollback capability
- Zero-downtime deployment support

### Data Migration
- Automated data migration scripts
- Data validation post-migration
- Rollback procedures for failed migrations

## Future Enhancements

### Planned Improvements
- Database partitioning for large tables
- Read replicas for improved performance
- Advanced caching strategies
- Real-time data synchronization
- Multi-tenant database architecture

### Scalability Considerations
- Horizontal scaling support
- Database sharding strategy
- Microservices database design
- Event sourcing implementation
