# Database Management System for Menilinks BI Platform

## Overview

This document describes the comprehensive database management system for the Menilinks BI Platform. The system provides automatic database synchronization, monitoring, backup, and health checking capabilities.

## Features

### 🔄 Automatic Database Synchronization
- **Real-time Model Detection**: Automatically detects changes in Django model files
- **Migration Generation**: Generates migrations when models are modified
- **Migration Application**: Applies migrations automatically to keep database in sync
- **Rollback Support**: Automatic rollback on migration failures

### 📊 Database Monitoring
- **Health Checks**: Continuous database health monitoring
- **Performance Metrics**: Real-time performance tracking
- **Table Integrity**: Automatic table integrity verification
- **Migration Status**: Track applied and pending migrations

### 💾 Backup & Recovery
- **Automatic Backups**: Creates backups before schema changes
- **Backup Management**: Organizes and manages backup files
- **Recovery Procedures**: Easy database restoration from backups
- **Backup Cleanup**: Automatic cleanup of old backup files

### 🛠️ Management Tools
- **Django Management Commands**: Easy-to-use Django commands
- **Service Management**: Start/stop/restart database sync service
- **Status Monitoring**: Real-time status and health information
- **Log Management**: Comprehensive logging and log viewing

## Quick Start

### 1. Install Dependencies

```bash
# Activate virtual environment
source bivenv/bin/activate

# Install required packages
pip install watchdog psutil
```

### 2. Start Database Sync Service

```bash
# Start the service
./start_database_sync.sh start

# Check status
./start_database_sync.sh status

# View logs
./start_database_sync.sh logs
```

### 3. Use Django Management Commands

```bash
# Check database status
python manage.py sync_database --status

# Create backup
python manage.py sync_database --backup-only

# Sync database with backup
python manage.py sync_database --backup

# Restore from backup
python manage.py sync_database --restore backups/backup_20241212_143022.sqlite3
```

## Database Schema

### Core Tables

The system includes 125+ tables organized into the following categories:

#### Authentication & User Management
- `auth_user` - Django user authentication
- `accounts_user_profile` - Extended user profiles
- `accounts_user_activity` - User activity tracking

#### Chatbot System
- `chat_sessions` - Chat session management
- `chat_messages` - Individual chat messages
- `chat_audit` - Comprehensive audit logging
- `chatbot_intents` - NLP intent definitions
- `chatbot_entities` - Entity extraction definitions
- `chatbot_configurations` - Global chatbot settings
- `chatbot_analytics` - Performance analytics

#### Data Management
- `data_sources` - Data source definitions
- `data_uploads` - Upload tracking
- `data_validation_rules` - Data validation rules
- `weighbridge_logs` - Weighbridge data
- `sales_data` - Sales and revenue data
- `expenses` - Expense tracking

#### Sales & Customer Management
- `customers_customer` - Customer information
- `sales_quotation` - Sales quotations
- `sales_order` - Sales orders
- `sales_invoice` - Sales invoices
- `sales_opportunity` - Sales opportunities

#### Project Management
- `projects_project` - Project information
- `projects_task` - Project tasks
- `projects_expense` - Project expenses
- `projects_resource` - Project resources

#### Machine Learning & Analytics
- `ml_models_mlmodel` - ML model metadata
- `ml_models_prediction` - Model predictions
- `ml_models_anomalydetection` - Anomaly detection
- `ml_models_whatifscenario` - What-if scenarios

#### Reporting & Analytics
- `report_analytics` - Report analytics
- `alert_analytics` - Alert analytics
- `dashboard_dashboard` - Dashboard configurations

## Automatic Synchronization

### How It Works

1. **File Monitoring**: The service monitors all `models.py` files in the project
2. **Change Detection**: When a model file is modified, the service detects the change
3. **Backup Creation**: Creates a backup of the current database
4. **Migration Generation**: Runs `makemigrations` for affected apps
5. **Migration Application**: Applies the generated migrations
6. **Verification**: Verifies that migrations were applied successfully
7. **Rollback**: If anything fails, automatically restores from backup

### Example Workflow

```python
# 1. Modify a model (e.g., add a new field)
class Customer(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)  # New field added
    
# 2. Save the file - service automatically detects change
# 3. Service creates backup
# 4. Service generates migration
# 5. Service applies migration
# 6. Database is now synchronized
```

## Service Management

### Starting the Service

```bash
# Start the database sync service
./start_database_sync.sh start

# The service will:
# - Monitor model files for changes
# - Automatically sync database when changes detected
# - Create backups before changes
# - Log all activities
```

### Service Commands

```bash
# Start service
./start_database_sync.sh start

# Stop service
./start_database_sync.sh stop

# Restart service
./start_database_sync.sh restart

# Check status
./start_database_sync.sh status

# View logs
./start_database_sync.sh logs

# Follow logs in real-time
./start_database_sync.sh logs -f

# Show help
./start_database_sync.sh help
```

### Service Configuration

The service configuration is in `start_database_sync.sh`:

```bash
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$PROJECT_ROOT/bivenv"
LOG_FILE="$PROJECT_ROOT/database_sync.log"
PID_FILE="$PROJECT_ROOT/database_sync.pid"
```

## Django Management Commands

### sync_database Command

```bash
# Show database status
python manage.py sync_database --status

# Create backup only
python manage.py sync_database --backup-only

# Sync with backup
python manage.py sync_database --backup

# Sync specific apps
python manage.py sync_database --apps chatbot analytics

# Force sync (ignore conflicts)
python manage.py sync_database --force

# Restore from backup
python manage.py sync_database --restore backups/backup_20241212_143022.sqlite3
```

### Command Options

- `--backup`: Create backup before syncing
- `--force`: Force sync even with conflicts
- `--apps`: Sync specific apps only
- `--status`: Show status only
- `--backup-only`: Create backup only
- `--restore`: Restore from backup file

## Database Monitoring

### Health Checks

The system performs continuous health checks:

- **Connection Health**: Verifies database connectivity
- **Table Integrity**: Checks all tables are accessible
- **Migration Status**: Tracks applied and pending migrations
- **Performance Metrics**: Monitors database performance

### Monitoring Dashboard

Access the monitoring dashboard at `/database/dashboard/` (requires authentication):

- Real-time database status
- Table statistics and health
- Migration history
- Performance metrics
- Backup status

### API Endpoints

```bash
# Get database status
GET /api/database/status/

# Get table details
GET /api/database/table/{table_name}/

# Get migration history
GET /api/database/migrations/
```

## Backup Management

### Automatic Backups

- Created before every schema change
- Timestamped with format: `backup_YYYYMMDD_HHMMSS.sqlite3`
- Stored in `backups/` directory
- Automatic cleanup of old backups (configurable)

### Manual Backups

```bash
# Create backup
python manage.py sync_database --backup-only

# List backups
ls -la backups/

# Restore from backup
python manage.py sync_database --restore backups/backup_20241212_143022.sqlite3
```

### Backup Configuration

Backup settings in `database_sync_service.py`:

```python
class DatabaseBackupManager:
    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = Path(backup_dir)
    
    def cleanup_old_backups(self, keep_days: int = 7):
        # Automatically delete backups older than 7 days
```

## Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check virtual environment
ls -la bivenv/bin/python

# Check dependencies
source bivenv/bin/activate
python -c "import watchdog, psutil"

# Check logs
./start_database_sync.sh logs
```

#### Migration Failures
```bash
# Check migration status
python manage.py showmigrations

# Check for conflicts
python manage.py makemigrations --dry-run

# Reset migrations (if needed)
python manage.py migrate --fake-initial
```

#### Database Connection Issues
```bash
# Check database file
ls -la db.sqlite3

# Check permissions
chmod 644 db.sqlite3

# Test connection
python manage.py dbshell
```

### Log Files

- **Service Log**: `database_sync.log`
- **Django Log**: `server.log`
- **Backup Log**: Check backup timestamps

### Debug Mode

```bash
# Run service in debug mode
python database_sync_service.py --project-root . --no-backup

# Check detailed status
python database_sync_service.py --status
```

## Performance Optimization

### Database Optimization

```sql
-- Optimize database
VACUUM;

-- Analyze tables
ANALYZE;

-- Reindex
REINDEX;
```

### Service Optimization

- **Debouncing**: 2-second debounce for file changes
- **Connection Pooling**: Efficient database connections
- **Background Processing**: Non-blocking operations
- **Memory Management**: Automatic cleanup

## Security Considerations

### Access Control

- All endpoints require authentication
- Role-based access control (RBAC)
- Audit logging for all operations
- Secure backup storage

### Data Protection

- Encrypted sensitive fields
- Secure backup procedures
- Access logging
- Data validation

## Development Workflow

### Adding New Models

1. **Create Model**: Add new model to `models.py`
2. **Save File**: Service detects change automatically
3. **Migration Generated**: Service creates migration
4. **Migration Applied**: Database updated automatically
5. **Verification**: Check status to confirm success

### Modifying Existing Models

1. **Modify Model**: Update existing model fields
2. **Save File**: Service detects change
3. **Backup Created**: Automatic backup before changes
4. **Migration Applied**: Changes applied to database
5. **Rollback Available**: Automatic rollback if needed

### Testing Changes

```bash
# Test migration generation
python manage.py makemigrations --dry-run

# Test migration application
python manage.py migrate --plan

# Check database integrity
python manage.py sync_database --status
```

## Production Deployment

### Service Installation

```bash
# Install as system service
sudo cp start_database_sync.sh /usr/local/bin/
sudo chmod +x /usr/local/bin/start_database_sync.sh

# Create systemd service
sudo nano /etc/systemd/system/database-sync.service
```

### Systemd Service Configuration

```ini
[Unit]
Description=Database Sync Service
After=network.target

[Service]
Type=forking
User=www-data
WorkingDirectory=/path/to/project
ExecStart=/usr/local/bin/start_database_sync.sh start
ExecStop=/usr/local/bin/start_database_sync.sh stop
Restart=always

[Install]
WantedBy=multi-user.target
```

### Monitoring in Production

- **Log Monitoring**: Monitor log files for errors
- **Health Checks**: Regular health check endpoints
- **Backup Monitoring**: Monitor backup creation and storage
- **Performance Monitoring**: Track database performance

## Support and Maintenance

### Regular Maintenance

- **Daily**: Check service status and logs
- **Weekly**: Review backup retention and cleanup
- **Monthly**: Review performance metrics
- **Quarterly**: Update dependencies and security patches

### Support Resources

- **Documentation**: This README and schema documentation
- **Logs**: Service and Django logs
- **Status Commands**: Built-in status checking
- **Backup Recovery**: Automatic and manual recovery procedures

## Conclusion

The database management system provides comprehensive automation for keeping your database synchronized with model changes. The system includes monitoring, backup, and recovery capabilities to ensure data integrity and system reliability.

For questions or issues, check the logs and use the built-in status commands to diagnose problems.
