"""
Django management command for database synchronization
"""

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.db.migrations.state import ProjectState
import subprocess
import sys
import os
from pathlib import Path
from datetime import datetime
import json


class Command(BaseCommand):
    help = 'Synchronize database with model changes'

    def add_arguments(self, parser):
        parser.add_argument(
            '--backup',
            action='store_true',
            help='Create backup before syncing',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force sync even if there are conflicts',
        )
        parser.add_argument(
            '--apps',
            nargs='+',
            help='Specific apps to sync',
        )
        parser.add_argument(
            '--status',
            action='store_true',
            help='Show database status only',
        )
        parser.add_argument(
            '--backup-only',
            action='store_true',
            help='Create backup only',
        )
        parser.add_argument(
            '--restore',
            type=str,
            help='Restore from backup file',
        )

    def handle(self, *args, **options):
        if options['status']:
            self.show_status()
            return
        
        if options['backup_only']:
            self.create_backup()
            return
        
        if options['restore']:
            self.restore_backup(options['restore'])
            return
        
        # Perform full sync
        self.sync_database(options)

    def show_status(self):
        """Show database status"""
        self.stdout.write(self.style.SUCCESS('Database Status:'))
        
        # Check connection
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                self.stdout.write('  ✓ Database connection: OK')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  ✗ Database connection: FAILED - {e}'))
            return
        
        # Get migration status
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        if plan:
            self.stdout.write(f'  ⚠ Pending migrations: {len(plan)}')
            for app, migration in plan:
                self.stdout.write(f'    - {app}: {migration}')
        else:
            self.stdout.write('  ✓ Pending migrations: None')
        
        # Get database stats
        try:
            with connection.cursor() as cursor:
                cursor.execute("PRAGMA page_count")
                page_count = cursor.fetchone()[0]
                cursor.execute("PRAGMA page_size")
                page_size = cursor.fetchone()[0]
                size_mb = (page_count * page_size) / (1024 * 1024)
                
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name NOT LIKE 'sqlite_%'
                """)
                tables = cursor.fetchall()
                
                self.stdout.write(f'  📊 Database size: {size_mb:.2f} MB')
                self.stdout.write(f'  📋 Total tables: {len(tables)}')
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  ✗ Could not get database stats: {e}'))

    def create_backup(self):
        """Create database backup"""
        backup_dir = Path('backups')
        backup_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"backup_{timestamp}.sqlite3"
        backup_path = backup_dir / backup_filename
        
        try:
            import shutil
            db_path = settings.DATABASES['default']['NAME']
            shutil.copy2(db_path, backup_path)
            
            self.stdout.write(
                self.style.SUCCESS(f'Backup created: {backup_path}')
            )
        except Exception as e:
            raise CommandError(f'Failed to create backup: {e}')

    def restore_backup(self, backup_path):
        """Restore database from backup"""
        if not os.path.exists(backup_path):
            raise CommandError(f'Backup file not found: {backup_path}')
        
        try:
            import shutil
            db_path = settings.DATABASES['default']['NAME']
            shutil.copy2(backup_path, db_path)
            
            self.stdout.write(
                self.style.SUCCESS(f'Database restored from: {backup_path}')
            )
        except Exception as e:
            raise CommandError(f'Failed to restore backup: {e}')

    def sync_database(self, options):
        """Perform database synchronization"""
        self.stdout.write('Starting database synchronization...')
        
        # Create backup if requested
        if options['backup']:
            self.create_backup()
        
        # Check for pending migrations
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        if not plan:
            self.stdout.write(self.style.SUCCESS('No pending migrations found.'))
            return
        
        self.stdout.write(f'Found {len(plan)} pending migrations:')
        for app, migration in plan:
            self.stdout.write(f'  - {app}: {migration}')
        
        # Generate migrations if needed
        apps_to_sync = options['apps'] if options['apps'] else [app for app, _ in plan]
        
        for app in apps_to_sync:
            self.stdout.write(f'Generating migrations for {app}...')
            try:
                result = subprocess.run([
                    sys.executable, 'manage.py', 'makemigrations', app
                ], capture_output=True, text=True)
                
                if result.returncode == 0:
                    if result.stdout.strip():
                        self.stdout.write(self.style.SUCCESS(f'Generated migrations for {app}'))
                        self.stdout.write(result.stdout)
                    else:
                        self.stdout.write(f'No new migrations needed for {app}')
                else:
                    self.stdout.write(self.style.WARNING(f'Migration generation for {app}: {result.stderr}'))
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Error generating migrations for {app}: {e}'))
        
        # Apply migrations
        self.stdout.write('Applying migrations...')
        try:
            result = subprocess.run([
                sys.executable, 'manage.py', 'migrate'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                self.stdout.write(self.style.SUCCESS('Migrations applied successfully'))
                if result.stdout:
                    self.stdout.write(result.stdout)
            else:
                raise CommandError(f'Migration failed: {result.stderr}')
                
        except Exception as e:
            raise CommandError(f'Error applying migrations: {e}')
        
        # Verify sync
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        if not plan:
            self.stdout.write(self.style.SUCCESS('Database synchronization completed successfully!'))
        else:
            self.stdout.write(self.style.WARNING(f'Some migrations still pending: {len(plan)}'))
            for app, migration in plan:
                self.stdout.write(f'  - {app}: {migration}')
