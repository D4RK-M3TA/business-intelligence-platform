"""
Database Synchronization Service for Menilinks BI Platform
Automatically updates database tables when backend changes are made
"""

import os
import sys
import logging
import subprocess
import signal
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import django
from django.conf import settings
from django.core.management import execute_from_command_line
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.db.migrations.state import ProjectState
from django.apps import apps

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('database_sync.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class MigrationStatus:
    """Migration status information"""
    app_name: str
    migration_name: str
    applied: bool
    applied_at: Optional[datetime] = None
    dependencies: List[str] = None


class DatabaseHealthChecker:
    """Checks database health and connectivity"""
    
    def __init__(self):
        self.connection_errors = 0
        self.max_connection_errors = 5
        
    def check_connection(self) -> bool:
        """Check database connection"""
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                if result and result[0] == 1:
                    self.connection_errors = 0
                    return True
        except Exception as e:
            self.connection_errors += 1
            logger.error(f"Database connection error: {e}")
            if self.connection_errors >= self.max_connection_errors:
                logger.critical("Too many connection errors, stopping sync service")
                return False
        return False
    
    def check_table_integrity(self) -> Dict[str, bool]:
        """Check table integrity"""
        integrity_status = {}
        try:
            with connection.cursor() as cursor:
                # Get all table names
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name NOT LIKE 'sqlite_%'
                """)
                tables = cursor.fetchall()
                
                for table in tables:
                    table_name = table[0]
                    try:
                        # Check if table is accessible
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name} LIMIT 1")
                        integrity_status[table_name] = True
                    except Exception as e:
                        logger.warning(f"Table {table_name} integrity check failed: {e}")
                        integrity_status[table_name] = False
                        
        except Exception as e:
            logger.error(f"Table integrity check failed: {e}")
            
        return integrity_status
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        stats = {}
        try:
            with connection.cursor() as cursor:
                # Get database size
                cursor.execute("PRAGMA page_count")
                page_count = cursor.fetchone()[0]
                cursor.execute("PRAGMA page_size")
                page_size = cursor.fetchone()[0]
                stats['size_bytes'] = page_count * page_size
                
                # Get table counts
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name NOT LIKE 'sqlite_%'
                """)
                tables = cursor.fetchall()
                
                table_counts = {}
                for table in tables:
                    table_name = table[0]
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                        count = cursor.fetchone()[0]
                        table_counts[table_name] = count
                    except Exception:
                        table_counts[table_name] = 0
                
                stats['table_counts'] = table_counts
                stats['total_tables'] = len(tables)
                
        except Exception as e:
            logger.error(f"Failed to get database stats: {e}")
            
        return stats


class MigrationManager:
    """Manages Django migrations"""
    
    def __init__(self):
        self.executor = MigrationExecutor(connection)
        self.project_state = self.executor.loader.project_state()
        
    def get_pending_migrations(self) -> List[Tuple[str, str]]:
        """Get list of pending migrations"""
        try:
            plan = self.executor.migration_plan(
                self.executor.loader.graph.leaf_nodes()
            )
            return [(app, migration) for app, migration in plan]
        except Exception as e:
            logger.error(f"Error getting pending migrations: {e}")
            return []
    
    def get_applied_migrations(self) -> List[MigrationStatus]:
        """Get list of applied migrations"""
        applied_migrations = []
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT app, name, applied 
                    FROM django_migrations 
                    ORDER BY applied DESC
                """)
                for row in cursor.fetchall():
                    applied_migrations.append(MigrationStatus(
                        app_name=row[0],
                        migration_name=row[1],
                        applied=bool(row[2]),
                        applied_at=row[2] if row[2] else None
                    ))
        except Exception as e:
            logger.error(f"Error getting applied migrations: {e}")
            
        return applied_migrations
    
    def apply_migrations(self, migrations: List[Tuple[str, str]]) -> bool:
        """Apply pending migrations"""
        if not migrations:
            logger.info("No pending migrations to apply")
            return True
            
        try:
            logger.info(f"Applying {len(migrations)} migrations...")
            
            for app, migration in migrations:
                logger.info(f"Applying migration {migration} for app {app}")
                
                # Apply migration
                self.executor.apply_migration(
                    self.project_state,
                    self.executor.loader.get_migration(app, migration)
                )
                
                # Record migration
                with connection.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO django_migrations (app, name, applied)
                        VALUES (%s, %s, %s)
                    """, [app, migration, datetime.now()])
                
                logger.info(f"Successfully applied migration {migration} for app {app}")
                
            return True
            
        except Exception as e:
            logger.error(f"Error applying migrations: {e}")
            return False
    
    def rollback_migration(self, app: str, migration: str) -> bool:
        """Rollback a specific migration"""
        try:
            logger.info(f"Rolling back migration {migration} for app {app}")
            
            # Get the migration object
            migration_obj = self.executor.loader.get_migration(app, migration)
            
            # Rollback the migration
            self.executor.migrate(
                self.project_state,
                [(app, migration_obj.dependencies[0][1]) if migration_obj.dependencies else (app, None)]
            )
            
            # Remove migration record
            with connection.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM django_migrations 
                    WHERE app = %s AND name = %s
                """, [app, migration])
            
            logger.info(f"Successfully rolled back migration {migration} for app {app}")
            return True
            
        except Exception as e:
            logger.error(f"Error rolling back migration: {e}")
            return False


class ModelChangeDetector:
    """Detects changes in Django models"""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.model_files = self._find_model_files()
        self.last_checksums = self._get_file_checksums()
        
    def _find_model_files(self) -> List[Path]:
        """Find all model files in the project"""
        model_files = []
        for app_dir in self.project_root.glob("*/"):
            if app_dir.is_dir() and (app_dir / "models.py").exists():
                model_files.append(app_dir / "models.py")
        return model_files
    
    def _get_file_checksums(self) -> Dict[str, int]:
        """Get checksums of model files"""
        checksums = {}
        for model_file in self.model_files:
            try:
                checksums[str(model_file)] = model_file.stat().st_mtime
            except Exception as e:
                logger.warning(f"Could not get checksum for {model_file}: {e}")
        return checksums
    
    def detect_changes(self) -> List[str]:
        """Detect changes in model files"""
        changed_files = []
        current_checksums = self._get_file_checksums()
        
        for file_path, current_checksum in current_checksums.items():
            last_checksum = self.last_checksums.get(file_path)
            if last_checksum != current_checksum:
                changed_files.append(file_path)
                logger.info(f"Detected change in model file: {file_path}")
        
        self.last_checksums = current_checksums
        return changed_files
    
    def get_affected_apps(self, changed_files: List[str]) -> List[str]:
        """Get apps affected by model changes"""
        affected_apps = []
        for file_path in changed_files:
            app_name = Path(file_path).parent.name
            if app_name not in affected_apps:
                affected_apps.append(app_name)
        return affected_apps


class DatabaseBackupManager:
    """Manages database backups"""
    
    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        
    def create_backup(self, database_path: str) -> Optional[str]:
        """Create a database backup"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"backup_{timestamp}.sqlite3"
            backup_path = self.backup_dir / backup_filename
            
            # Copy database file
            import shutil
            shutil.copy2(database_path, backup_path)
            
            logger.info(f"Created backup: {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            logger.error(f"Failed to create backup: {e}")
            return None
    
    def restore_backup(self, backup_path: str, database_path: str) -> bool:
        """Restore database from backup"""
        try:
            import shutil
            shutil.copy2(backup_path, database_path)
            logger.info(f"Restored database from backup: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to restore backup: {e}")
            return False
    
    def cleanup_old_backups(self, keep_days: int = 7) -> int:
        """Clean up old backup files"""
        cutoff_date = datetime.now() - timedelta(days=keep_days)
        deleted_count = 0
        
        for backup_file in self.backup_dir.glob("backup_*.sqlite3"):
            try:
                if backup_file.stat().st_mtime < cutoff_date.timestamp():
                    backup_file.unlink()
                    deleted_count += 1
                    logger.info(f"Deleted old backup: {backup_file}")
            except Exception as e:
                logger.warning(f"Could not delete backup {backup_file}: {e}")
        
        return deleted_count


class DatabaseSyncService:
    """Main database synchronization service"""
    
    def __init__(self, project_root: str, auto_backup: bool = True):
        self.project_root = project_root
        self.auto_backup = auto_backup
        
        # Initialize components
        self.health_checker = DatabaseHealthChecker()
        self.migration_manager = MigrationManager()
        self.change_detector = ModelChangeDetector(project_root)
        self.backup_manager = DatabaseBackupManager()
        
        # Setup Django
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
        django.setup()
        
        # Observer for file changes
        self.observer = Observer()
        self.event_handler = ModelFileHandler(self)
        
    def start_monitoring(self):
        """Start monitoring for model changes"""
        logger.info("Starting database sync service...")
        
        # Schedule the observer
        self.observer.schedule(
            self.event_handler,
            self.project_root,
            recursive=True
        )
        self.observer.start()
        
        logger.info("Database sync service started. Monitoring for changes...")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop_monitoring()
    
    def stop_monitoring(self):
        """Stop monitoring for changes"""
        logger.info("Stopping database sync service...")
        self.observer.stop()
        self.observer.join()
        logger.info("Database sync service stopped.")
    
    def handle_model_changes(self, changed_files: List[str]):
        """Handle detected model changes"""
        logger.info(f"Handling changes in {len(changed_files)} files...")
        
        # Check database health
        if not self.health_checker.check_connection():
            logger.error("Database connection failed, skipping sync")
            return
        
        # Create backup if enabled
        if self.auto_backup:
            backup_path = self.backup_manager.create_backup(settings.DATABASES['default']['NAME'])
            if not backup_path:
                logger.error("Failed to create backup, aborting sync")
                return
        
        try:
            # Get affected apps
            affected_apps = self.change_detector.get_affected_apps(changed_files)
            logger.info(f"Affected apps: {affected_apps}")
            
            # Generate new migrations
            self._generate_migrations(affected_apps)
            
            # Apply migrations
            pending_migrations = self.migration_manager.get_pending_migrations()
            if pending_migrations:
                success = self.migration_manager.apply_migrations(pending_migrations)
                if success:
                    logger.info("Successfully applied all migrations")
                else:
                    logger.error("Failed to apply migrations")
                    if self.auto_backup and backup_path:
                        logger.info("Rolling back to backup...")
                        self.backup_manager.restore_backup(backup_path, settings.DATABASES['default']['NAME'])
            else:
                logger.info("No pending migrations to apply")
                
        except Exception as e:
            logger.error(f"Error handling model changes: {e}")
            if self.auto_backup and backup_path:
                logger.info("Rolling back to backup due to error...")
                self.backup_manager.restore_backup(backup_path, settings.DATABASES['default']['NAME'])
    
    def _generate_migrations(self, apps: List[str]):
        """Generate migrations for affected apps"""
        for app in apps:
            try:
                logger.info(f"Generating migrations for app: {app}")
                
                # Run makemigrations command
                result = subprocess.run([
                    sys.executable, 'manage.py', 'makemigrations', app
                ], capture_output=True, text=True, cwd=self.project_root)
                
                if result.returncode == 0:
                    logger.info(f"Successfully generated migrations for {app}")
                    if result.stdout:
                        logger.info(f"Migration output: {result.stdout}")
                else:
                    logger.error(f"Failed to generate migrations for {app}: {result.stderr}")
                    
            except Exception as e:
                logger.error(f"Error generating migrations for {app}: {e}")
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Get current sync status"""
        status = {
            'service_running': self.observer.is_alive(),
            'database_healthy': self.health_checker.check_connection(),
            'pending_migrations': len(self.migration_manager.get_pending_migrations()),
            'applied_migrations': len(self.migration_manager.get_applied_migrations()),
            'database_stats': self.health_checker.get_database_stats(),
            'table_integrity': self.health_checker.check_table_integrity(),
            'last_check': datetime.now().isoformat()
        }
        return status


class ModelFileHandler(FileSystemEventHandler):
    """File system event handler for model changes"""
    
    def __init__(self, sync_service: DatabaseSyncService):
        self.sync_service = sync_service
        self.debounce_time = 2.0  # seconds
        self.last_change_time = 0
        
    def on_modified(self, event):
        """Handle file modification events"""
        if event.is_directory:
            return
            
        if event.src_path.endswith('models.py'):
            current_time = time.time()
            
            # Debounce rapid changes
            if current_time - self.last_change_time < self.debounce_time:
                return
                
            self.last_change_time = current_time
            
            logger.info(f"Model file changed: {event.src_path}")
            
            # Detect all changes
            changed_files = self.sync_service.change_detector.detect_changes()
            
            # Handle changes
            if changed_files:
                self.sync_service.handle_model_changes(changed_files)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Database Sync Service')
    parser.add_argument('--project-root', default='.', help='Project root directory')
    parser.add_argument('--no-backup', action='store_true', help='Disable automatic backups')
    parser.add_argument('--status', action='store_true', help='Show sync status and exit')
    
    args = parser.parse_args()
    
    # Setup Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
    django.setup()
    
    # Create sync service
    sync_service = DatabaseSyncService(
        project_root=args.project_root,
        auto_backup=not args.no_backup
    )
    
    if args.status:
        # Show status and exit
        status = sync_service.get_sync_status()
        print("Database Sync Service Status:")
        print(f"  Service Running: {status['service_running']}")
        print(f"  Database Healthy: {status['database_healthy']}")
        print(f"  Pending Migrations: {status['pending_migrations']}")
        print(f"  Applied Migrations: {status['applied_migrations']}")
        print(f"  Total Tables: {status['database_stats'].get('total_tables', 0)}")
        print(f"  Database Size: {status['database_stats'].get('size_bytes', 0)} bytes")
        print(f"  Last Check: {status['last_check']}")
        
        # Show table integrity
        print("\nTable Integrity:")
        for table, healthy in status['table_integrity'].items():
            status_icon = "✓" if healthy else "✗"
            print(f"  {status_icon} {table}")
        
        return
    
    # Start monitoring
    try:
        sync_service.start_monitoring()
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
    finally:
        sync_service.stop_monitoring()


if __name__ == '__main__':
    main()
