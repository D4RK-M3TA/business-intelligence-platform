"""
Comprehensive Audit Logging System
Tracks all user activities, data access, and security events
"""

import json
import logging
from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.cache import cache
from django.conf import settings
from .models import AuditLog, SecurityIncident
import uuid

logger = logging.getLogger(__name__)
User = get_user_model()


class AuditLogger:
    """
    Centralized audit logging service
    """
    
    @staticmethod
    def log_event(event_type, action, user=None, request=None, resource=None, 
                  old_values=None, new_values=None, risk_level='low', **kwargs):
        """
        Log an audit event
        """
        # Skip audit logging for admin users to reduce noise
        if user and (user.is_superuser or user.username == 'admin'):
            return None
            
        try:
            # Sanitize request data
            request_data = {}
            request_path = ''
            request_method = ''
            user_ip = None
            user_agent = ''
            session_id = ''
            processing_time = None
            response_status = None
            
            if request:
                request_path = request.path
                request_method = request.method
                user_ip = AuditLogger._get_client_ip(request)
                user_agent = request.META.get('HTTP_USER_AGENT', '')
                session_id = request.session.session_key if hasattr(request, 'session') else ''
                processing_time = getattr(request, '_processing_time', None)
                
                # Sanitize request data
                if hasattr(request, 'data'):
                    request_data = AuditLogger._sanitize_data(request.data)
                elif request.method in ['POST', 'PUT', 'PATCH']:
                    request_data = AuditLogger._sanitize_data(request.POST.dict())
            
            # Determine event category
            event_category = AuditLogger._get_event_category(event_type)
            
            # Create audit log entry
            audit_log = AuditLog.objects.create(
                event_type=event_type,
                event_category=event_category,
                user=user,
                user_ip=user_ip,
                user_agent=user_agent,
                session_id=session_id,
                action=action,
                resource=resource or request_path,
                resource_type=kwargs.get('resource_type', ''),
                request_method=request_method,
                request_path=request_path,
                request_data=request_data,
                response_status=response_status,
                old_values=old_values or {},
                new_values=new_values or {},
                risk_level=risk_level,
                compliance_tags=kwargs.get('compliance_tags', []),
                processing_time=processing_time,
                additional_data=kwargs.get('additional_data', {})
            )
            
            # Log to file for immediate monitoring
            logger.info(f"Audit: {event_type} - {action} by {user or 'Anonymous'} at {request_path}")
            
            return audit_log
            
        except Exception as e:
            logger.error(f"Failed to create audit log: {e}")
            return None
    
    @staticmethod
    def log_security_incident(incident_type, description, request=None, user=None, 
                             severity='medium', **kwargs):
        """
        Log a security incident
        """
        # Skip security incident logging for admin users to reduce noise
        if user and (user.is_superuser or user.username == 'admin'):
            return None
            
        try:
            ip_address = None
            user_agent = ''
            request_path = ''
            request_method = ''
            request_data = {}
            
            if request:
                ip_address = AuditLogger._get_client_ip(request)
                user_agent = request.META.get('HTTP_USER_AGENT', '')
                request_path = request.path
                request_method = request.method
                request_data = AuditLogger._sanitize_data(getattr(request, 'data', {}))
            
            incident = SecurityIncident.objects.create(
                incident_type=incident_type,
                severity=severity,
                description=description,
                ip_address=ip_address,
                user_agent=user_agent,
                user=user,
                request_path=request_path,
                request_method=request_method,
                request_data=request_data,
                additional_data=kwargs.get('additional_data', {})
            )
            
            # Log critical incidents immediately
            if severity in ['high', 'critical']:
                logger.critical(f"Security incident: {incident_type} - {description}")
            
            return incident
            
        except Exception as e:
            logger.error(f"Failed to create security incident log: {e}")
            return None
    
    @staticmethod
    def _get_client_ip(request):
        """
        Get client IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    @staticmethod
    def _sanitize_data(data):
        """
        Sanitize sensitive data for logging
        """
        if not isinstance(data, dict):
            return {}
        
        sanitized = {}
        sensitive_fields = ['password', 'token', 'secret', 'key', 'ssn', 'credit_card']
        
        for key, value in data.items():
            key_lower = key.lower()
            if any(sensitive in key_lower for sensitive in sensitive_fields):
                sanitized[key] = '[REDACTED]'
            elif isinstance(value, (dict, list)):
                sanitized[key] = '[COMPLEX_DATA]'
            else:
                sanitized[key] = str(value)[:100]  # Limit length
        
        return sanitized
    
    @staticmethod
    def _get_event_category(event_type):
        """
        Determine event category from event type
        """
        category_mapping = {
            'login': 'authentication',
            'logout': 'authentication',
            'failed_login': 'authentication',
            'data_access': 'data_access',
            'data_create': 'data_modification',
            'data_update': 'data_modification',
            'data_delete': 'data_modification',
            'file_upload': 'data_modification',
            'api_call': 'api',
            'system_error': 'system',
            'security_incident': 'security',
        }
        
        return category_mapping.get(event_type, 'system')


class ComplianceReporter:
    """
    Generate compliance reports from audit logs
    """
    
    @staticmethod
    def generate_access_report(user, start_date, end_date):
        """
        Generate data access report for compliance
        """
        logs = AuditLog.objects.filter(
            user=user,
            timestamp__range=[start_date, end_date],
            event_category__in=['data_access', 'data_modification']
        ).order_by('timestamp')
        
        report = {
            'user': user.username,
            'period': f"{start_date} to {end_date}",
            'total_access_events': logs.count(),
            'data_access_events': logs.filter(event_category='data_access').count(),
            'data_modification_events': logs.filter(event_category='data_modification').count(),
            'unique_resources': logs.values('resource').distinct().count(),
            'events': []
        }
        
        for log in logs:
            report['events'].append({
                'timestamp': log.timestamp.isoformat(),
                'action': log.action,
                'resource': log.resource,
                'ip_address': log.user_ip,
                'risk_level': log.risk_level
            })
        
        return report
    
    @staticmethod
    def generate_security_incident_report(start_date, end_date):
        """
        Generate security incident report
        """
        incidents = SecurityIncident.objects.filter(
            detected_at__range=[start_date, end_date]
        ).order_by('-detected_at')
        
        report = {
            'period': f"{start_date} to {end_date}",
            'total_incidents': incidents.count(),
            'by_severity': {},
            'by_type': {},
            'incidents': []
        }
        
        # Count by severity
        for severity, _ in SecurityIncident.SEVERITY_LEVELS:
            count = incidents.filter(severity=severity).count()
            report['by_severity'][severity] = count
        
        # Count by type
        for incident_type, _ in SecurityIncident.INCIDENT_TYPES:
            count = incidents.filter(incident_type=incident_type).count()
            report['by_type'][incident_type] = count
        
        # Add incident details
        for incident in incidents:
            report['incidents'].append({
                'id': str(incident.id),
                'type': incident.get_incident_type_display(),
                'severity': incident.severity,
                'description': incident.description,
                'detected_at': incident.detected_at.isoformat(),
                'status': incident.status,
                'ip_address': incident.ip_address
            })
        
        return report
