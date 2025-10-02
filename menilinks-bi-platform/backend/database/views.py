"""
Database monitoring views for the Menilinks BI Platform
"""

from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.conf import settings
from django.core.management import execute_from_command_line
from django.db.migrations.executor import MigrationExecutor
from django.core.paginator import Paginator
from django.db.models import Q
import json
import os
from pathlib import Path
from datetime import datetime, timedelta
import sqlite3
from typing import Dict, List, Any, Optional


def public_dashboard(request):
    """Public database dashboard - no authentication required"""
    context = {
        'page_title': 'Database Monitoring (Public)',
        'database_info': get_database_info(),
        'table_stats': get_table_statistics(),
        'migration_status': get_migration_status(),
        'performance_metrics': get_performance_metrics(),
        'backup_status': get_backup_status(),
    }
    return render(request, 'database/dashboard.html', context)


# @login_required  # Temporarily disabled for testing
def database_dashboard(request):
    """Main database monitoring dashboard"""
    context = {
        'page_title': 'Database Monitoring',
        'database_info': get_database_info(),
        'table_stats': get_table_statistics(),
        'migration_status': get_migration_status(),
        'performance_metrics': get_performance_metrics(),
        'backup_status': get_backup_status(),
    }
    return render(request, 'database/dashboard.html', context)


def table_viewer(request, table_name):
    """Table viewer with search and pagination"""
    try:
        # Get query parameters
        page = request.GET.get('page', 1)
        search = request.GET.get('search', '')
        sort_by = request.GET.get('sort', '')
        sort_order = request.GET.get('order', 'asc')
        limit = min(int(request.GET.get('limit', 50)), 1000)  # Max 1000 rows
        
        # Get table data
        table_data = get_table_data_with_search(table_name, search, sort_by, sort_order, limit, page)
        
        context = {
            'page_title': f'Table Viewer - {table_name}',
            'table_name': table_name,
            'table_data': table_data,
            'search': search,
            'sort_by': sort_by,
            'sort_order': sort_order,
            'limit': limit,
        }
        return render(request, 'database/table_viewer.html', context)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def table_data_api(request, table_name):
    """API endpoint for table data with search and pagination"""
    try:
        # Get query parameters
        page = request.GET.get('page', 1)
        search = request.GET.get('search', '')
        sort_by = request.GET.get('sort', '')
        sort_order = request.GET.get('order', 'asc')
        limit = min(int(request.GET.get('limit', 50)), 1000)
        
        # Get table data
        table_data = get_table_data_with_search(table_name, search, sort_by, sort_order, limit, page)
        
        return JsonResponse(table_data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def search_tables_api(request):
    """API endpoint for searching across all tables"""
    try:
        search_term = request.GET.get('q', '')
        if not search_term:
            return JsonResponse({'results': []})
        
        results = search_across_tables(search_term)
        return JsonResponse({'results': results})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# @login_required  # Temporarily disabled for testing
def database_status_api(request):
    """API endpoint for real-time database status"""
    status = {
        'timestamp': datetime.now().isoformat(),
        'database_info': get_database_info(),
        'table_stats': get_table_statistics(),
        'migration_status': get_migration_status(),
        'performance_metrics': get_performance_metrics(),
        'backup_status': get_backup_status(),
        'health_status': get_health_status(),
    }
    return JsonResponse(status)


# @login_required  # Temporarily disabled for testing
def table_details_api(request, table_name):
    """API endpoint for detailed table information"""
    try:
        table_info = get_table_details(table_name)
        return JsonResponse(table_info)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# @login_required  # Temporarily disabled for testing
def migration_history_api(request):
    """API endpoint for migration history"""
    try:
        history = get_migration_history()
        return JsonResponse({'migrations': history})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def get_table_data_with_search(table_name: str, search: str = '', sort_by: str = '', sort_order: str = 'asc', limit: int = 50, page: int = 1) -> Dict[str, Any]:
    """Get table data with search, sorting, and pagination"""
    try:
        with connection.cursor() as cursor:
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            # Build query
            query = f"SELECT * FROM {table_name}"
            params = []
            
            # Add search conditions
            if search:
                search_conditions = []
                for col in column_names:
                    search_conditions.append(f"{col} LIKE %s")
                    params.append(f"%{search}%")
                query += " WHERE " + " OR ".join(search_conditions)
            
            # Add sorting
            if sort_by and sort_by in column_names:
                query += f" ORDER BY {sort_by} {sort_order.upper()}"
            
            # Get total count
            count_query = f"SELECT COUNT(*) FROM {table_name}"
            if search:
                count_query += " WHERE " + " OR ".join([f"{col} LIKE %s" for col in column_names])
                cursor.execute(count_query, params)
            else:
                cursor.execute(count_query)
            
            total_count = cursor.fetchone()[0]
            
            # Add pagination
            offset = (int(page) - 1) * limit
            query += f" LIMIT {limit} OFFSET {offset}"
            
            # Execute query
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            # Convert to list of dictionaries
            data = []
            for row in rows:
                row_dict = {}
                for i, value in enumerate(row):
                    if isinstance(value, datetime):
                        row_dict[column_names[i]] = value.isoformat()
                    else:
                        row_dict[column_names[i]] = value
                data.append(row_dict)
            
            # Calculate pagination info
            total_pages = (total_count + limit - 1) // limit
            has_previous = int(page) > 1
            has_next = int(page) < total_pages
            
            return {
                'table_name': table_name,
                'columns': column_names,
                'data': data,
                'total_count': total_count,
                'page': int(page),
                'limit': limit,
                'total_pages': total_pages,
                'has_previous': has_previous,
                'has_next': has_next,
                'search': search,
                'sort_by': sort_by,
                'sort_order': sort_order,
            }
            
    except Exception as e:
        return {'error': str(e)}


def search_across_tables(search_term: str) -> List[Dict[str, Any]]:
    """Search across all tables for the given term"""
    results = []
    
    try:
        with connection.cursor() as cursor:
            # Get all table names
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
            tables = cursor.fetchall()
            
            for table in tables:
                table_name = table[0]
                try:
                    # Get table schema
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = cursor.fetchall()
                    column_names = [col[1] for col in columns]
                    
                    # Build search query
                    search_conditions = []
                    for col in column_names:
                        search_conditions.append(f"{col} LIKE %s")
                    
                    query = f"SELECT * FROM {table_name} WHERE " + " OR ".join(search_conditions)
                    params = [f"%{search_term}%" for _ in column_names]
                    
                    # Execute search
                    cursor.execute(query, params)
                    matching_rows = cursor.fetchall()
                    
                    if matching_rows:
                        # Convert to list of dictionaries
                        table_results = []
                        for row in matching_rows:
                            row_dict = {'_table': table_name}
                            for i, value in enumerate(row):
                                if isinstance(value, datetime):
                                    row_dict[column_names[i]] = value.isoformat()
                                else:
                                    row_dict[column_names[i]] = value
                            table_results.append(row_dict)
                        
                        results.append({
                            'table_name': table_name,
                            'match_count': len(matching_rows),
                            'sample_results': table_results[:5]  # Limit to 5 results per table
                        })
                        
                except Exception as e:
                    # Skip tables that can't be searched
                    continue
                    
    except Exception as e:
        return []
    
    return results


def get_database_info() -> Dict[str, Any]:
    """Get basic database information"""
    try:
        with connection.cursor() as cursor:
            # Get database size
            cursor.execute("PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            cursor.execute("PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            size_bytes = page_count * page_size
            
            # Get database file info
            db_path = settings.DATABASES['default']['NAME']
            db_file = Path(db_path)
            
            info = {
                'name': db_file.name,
                'path': str(db_file.absolute()),
                'size_bytes': size_bytes,
                'size_mb': size_bytes / (1024 * 1024),
                'page_count': page_count,
                'page_size': page_size,
                'last_modified': datetime.fromtimestamp(db_file.stat().st_mtime).isoformat() if db_file.exists() else None,
                'exists': db_file.exists(),
            }
            
            return info
    except Exception as e:
        return {'error': str(e)}


def get_table_statistics() -> Dict[str, Any]:
    """Get statistics for all tables"""
    try:
        with connection.cursor() as cursor:
            # Get all table names
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """)
            tables = cursor.fetchall()
            
            table_stats = {}
            total_rows = 0
            
            for table in tables:
                table_name = table[0]
                try:
                    # Get row count
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    row_count = cursor.fetchone()[0]
                    total_rows += row_count
                    
                    # Get table schema
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = cursor.fetchall()
                    
                    table_stats[table_name] = {
                        'row_count': row_count,
                        'column_count': len(columns),
                        'columns': [col[1] for col in columns],  # Column names
                        'last_updated': get_table_last_updated(table_name),
                    }
                    
                except Exception as e:
                    table_stats[table_name] = {
                        'error': str(e),
                        'row_count': 0,
                        'column_count': 0,
                    }
            
            return {
                'total_tables': len(tables),
                'total_rows': total_rows,
                'tables': table_stats,
            }
            
    except Exception as e:
        return {'error': str(e)}


def get_table_details(table_name: str) -> Dict[str, Any]:
    """Get detailed information about a specific table"""
    try:
        with connection.cursor() as cursor:
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            # Get sample data
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 5")
            sample_data = cursor.fetchall()
            
            # Get column names for sample data
            column_names = [col[1] for col in columns]
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            row_count = cursor.fetchone()[0]
            
            # Get table size estimate
            cursor.execute(f"PRAGMA page_count")
            page_count = cursor.fetchone()[0]
            cursor.execute(f"PRAGMA page_size")
            page_size = cursor.fetchone()[0]
            
            details = {
                'name': table_name,
                'row_count': row_count,
                'columns': [
                    {
                        'name': col[1],
                        'type': col[2],
                        'not_null': bool(col[3]),
                        'default_value': col[4],
                        'primary_key': bool(col[5]),
                    }
                    for col in columns
                ],
                'sample_data': [
                    dict(zip(column_names, row))
                    for row in sample_data
                ],
                'last_updated': get_table_last_updated(table_name),
            }
            
            return details
            
    except Exception as e:
        return {'error': str(e)}


def get_migration_status() -> Dict[str, Any]:
    """Get current migration status"""
    try:
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        
        # Get applied migrations
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT app, name, applied 
                FROM django_migrations 
                ORDER BY applied DESC
            """)
            applied_migrations = cursor.fetchall()
        
        return {
            'pending_count': len(plan),
            'pending_migrations': [
                {'app': app, 'migration': migration}
                for app, migration in plan
            ],
            'applied_count': len(applied_migrations),
            'applied_migrations': [
                {
                    'app': row[0],
                    'migration': row[1],
                    'applied_at': row[2].isoformat() if row[2] else None,
                }
                for row in applied_migrations[:10]  # Last 10 migrations
            ],
        }
        
    except Exception as e:
        return {'error': str(e)}


def get_migration_history() -> List[Dict[str, Any]]:
    """Get complete migration history"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT app, name, applied 
                FROM django_migrations 
                ORDER BY applied DESC
            """)
            migrations = cursor.fetchall()
            
            return [
                {
                    'app': row[0],
                    'migration': row[1],
                    'applied_at': row[2].isoformat() if row[2] else None,
                }
                for row in migrations
            ]
            
    except Exception as e:
        return []


def get_performance_metrics() -> Dict[str, Any]:
    """Get database performance metrics"""
    try:
        with connection.cursor() as cursor:
            # Get SQLite performance settings
            cursor.execute("PRAGMA cache_size")
            cache_size = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA temp_store")
            temp_store = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA journal_mode")
            journal_mode = cursor.fetchone()[0]
            
            cursor.execute("PRAGMA synchronous")
            synchronous = cursor.fetchone()[0]
            
            # Get database statistics
            cursor.execute("PRAGMA stats")
            stats = cursor.fetchall()
            
            return {
                'cache_size': cache_size,
                'temp_store': temp_store,
                'journal_mode': journal_mode,
                'synchronous': synchronous,
                'stats': dict(stats) if stats else {},
                'connection_info': {
                    'database': connection.settings_dict.get('NAME'),
                    'engine': connection.settings_dict.get('ENGINE'),
                    'timeout': connection.settings_dict.get('TIMEOUT', 20),
                }
            }
            
    except Exception as e:
        return {'error': str(e)}


def get_backup_status() -> Dict[str, Any]:
    """Get backup status and information"""
    try:
        backup_dir = Path('backups')
        if not backup_dir.exists():
            return {
                'backup_dir_exists': False,
                'backup_count': 0,
                'latest_backup': None,
                'backup_size_total': 0,
            }
        
        backup_files = list(backup_dir.glob('backup_*.sqlite3'))
        backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        total_size = sum(f.stat().st_size for f in backup_files)
        
        return {
            'backup_dir_exists': True,
            'backup_count': len(backup_files),
            'latest_backup': {
                'name': backup_files[0].name,
                'size_bytes': backup_files[0].stat().st_size,
                'created_at': datetime.fromtimestamp(backup_files[0].stat().st_mtime).isoformat(),
            } if backup_files else None,
            'backup_size_total': total_size,
            'backup_size_total_mb': total_size / (1024 * 1024),
            'recent_backups': [
                {
                    'name': f.name,
                    'size_bytes': f.stat().st_size,
                    'created_at': datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
                }
                for f in backup_files[:5]  # Last 5 backups
            ],
        }
        
    except Exception as e:
        return {'error': str(e)}


def get_health_status() -> Dict[str, Any]:
    """Get overall database health status"""
    try:
        # Check connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            connection_healthy = True
    except Exception:
        connection_healthy = False
    
    # Check table integrity
    table_integrity = {}
    if connection_healthy:
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name NOT LIKE 'sqlite_%'
                """)
                tables = cursor.fetchall()
                
                for table in tables:
                    table_name = table[0]
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table_name} LIMIT 1")
                        table_integrity[table_name] = True
                    except Exception:
                        table_integrity[table_name] = False
        except Exception:
            pass
    
    # Check for pending migrations
    migration_status = get_migration_status()
    has_pending_migrations = migration_status.get('pending_count', 0) > 0
    
    # Overall health score
    health_score = 100
    issues = []
    
    if not connection_healthy:
        health_score -= 50
        issues.append("Database connection failed")
    
    if has_pending_migrations:
        health_score -= 20
        issues.append("Pending migrations")
    
    failed_tables = sum(1 for healthy in table_integrity.values() if not healthy)
    if failed_tables > 0:
        health_score -= 10 * failed_tables
        issues.append(f"{failed_tables} tables have integrity issues")
    
    return {
        'overall_health': 'healthy' if health_score >= 80 else 'warning' if health_score >= 50 else 'critical',
        'health_score': health_score,
        'connection_healthy': connection_healthy,
        'table_integrity': table_integrity,
        'has_pending_migrations': has_pending_migrations,
        'issues': issues,
        'last_check': datetime.now().isoformat(),
    }


def get_table_last_updated(table_name: str) -> Optional[str]:
    """Get the last update time for a table (approximate)"""
    try:
        with connection.cursor() as cursor:
            # Try to get the most recent timestamp from common timestamp fields
            timestamp_fields = ['updated_at', 'modified_at', 'last_modified', 'timestamp', 'created_at']
            
            for field in timestamp_fields:
                try:
                    cursor.execute(f"SELECT MAX({field}) FROM {table_name}")
                    result = cursor.fetchone()
                    if result and result[0]:
                        return result[0].isoformat() if hasattr(result[0], 'isoformat') else str(result[0])
                except Exception:
                    continue
            
            # If no timestamp field found, return None
            return None
            
    except Exception:
        return None
