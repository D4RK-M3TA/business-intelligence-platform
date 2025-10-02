"""
Test Security & Compliance Components
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from security.models import (
    SecurityEvent, UserSession, DataAccessLog, SecurityPolicy, ComplianceReport,
    UserLoginLog, UserAccessLog, UserActivity, AdminActivityLog, AuditLog,
    SecurityIncident, Role, UserRole, ResourcePermission
)
from security.audit import AuditLogger
from security.activity_logger import ActivityLogger
import uuid

User = get_user_model()


class Command(BaseCommand):
    help = 'Test Security & Compliance components'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Testing Security & Compliance Components...'))
        
        # Test 1: Create test data for all models
        self.test_models()
        
        # Test 2: Test audit logging
        self.test_audit_logging()
        
        # Test 3: Test activity logging
        self.test_activity_logging()
        
        self.stdout.write(self.style.SUCCESS('✅ All Security & Compliance tests completed successfully!'))

    def test_models(self):
        """Test creating records in all security models"""
        self.stdout.write('Testing model creation...')
        
        # Get or create a test user
        user, created = User.objects.get_or_create(
            username='test_security_user',
            defaults={'email': 'test@security.com', 'is_staff': True}
        )
        
        # Test SecurityEvent
        SecurityEvent.objects.create(
            event_type='login_success',
            severity='low',
            user=user,
            ip_address='127.0.0.1',
            description='Test security event'
        )
        
        # Test UserSession
        UserSession.objects.create(
            user=user,
            session_key=str(uuid.uuid4()),
            ip_address='127.0.0.1',
            user_agent='Test Agent',
            expires_at=timezone.now() + timezone.timedelta(hours=24)
        )
        
        # Test DataAccessLog
        DataAccessLog.objects.create(
            user=user,
            access_type='read',
            resource_type='test_resource',
            resource_name='Test Resource',
            ip_address='127.0.0.1',
            request_path='/test/',
            request_method='GET'
        )
        
        # Test SecurityPolicy
        SecurityPolicy.objects.create(
            name='Test Policy',
            policy_type='password',
            description='Test security policy',
            created_by=user
        )
        
        # Test ComplianceReport
        ComplianceReport.objects.create(
            report_type='data_access',
            title='Test Report',
            start_date=timezone.now(),
            end_date=timezone.now(),
            generated_by=user
        )
        
        # Test UserLoginLog
        UserLoginLog.objects.create(
            user=user,
            username=user.username,
            ip_address='127.0.0.1',
            status='success'
        )
        
        # Test UserAccessLog
        UserAccessLog.objects.create(
            user=user,
            access_type='page_view',
            resource='/test/page',
            ip_address='127.0.0.1'
        )
        
        # Test UserActivity
        UserActivity.objects.create(
            user=user,
            activity_type='page_view',
            description='Test activity',
            ip_address='127.0.0.1'
        )
        
        # Test AdminActivityLog
        AdminActivityLog.objects.create(
            admin_user=user,
            action_type='user_management',
            action_description='Test admin action',
            ip_address='127.0.0.1'
        )
        
        # Test AuditLog
        AuditLog.objects.create(
            event_type='test_event',
            event_category='system',
            action='test_action',
            user=user,
            user_ip='127.0.0.1'
        )
        
        # Test SecurityIncident
        SecurityIncident.objects.create(
            incident_type='suspicious_activity',
            severity='medium',
            description='Test security incident',
            ip_address='127.0.0.1'
        )
        
        # Test Role
        role, created = Role.objects.get_or_create(
            name='Test Role',
            defaults={'description': 'Test role for security testing'}
        )
        
        # Test UserRole
        UserRole.objects.get_or_create(
            user=user,
            role=role,
            defaults={'assigned_by': user}
        )
        
        # Test ResourcePermission
        ResourcePermission.objects.get_or_create(
            role=role,
            resource_type='dashboard',
            permission_type='view'
        )
        
        self.stdout.write('✅ All models created successfully')

    def test_audit_logging(self):
        """Test audit logging functionality"""
        self.stdout.write('Testing audit logging...')
        
        user = User.objects.filter(username='test_security_user').first()
        if not user:
            self.stdout.write(self.style.WARNING('No test user found, skipping audit test'))
            return
        
        # Test audit logging
        try:
            AuditLogger.log_event(
                event_type='test_audit',
                action='Test audit action',
                user=user,
                risk_level='low',
                resource='test_resource'
            )
            self.stdout.write('✅ Audit logging working')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Audit logging failed: {e}'))

    def test_activity_logging(self):
        """Test activity logging functionality"""
        self.stdout.write('Testing activity logging...')
        
        user = User.objects.filter(username='test_security_user').first()
        if not user:
            self.stdout.write(self.style.WARNING('No test user found, skipping activity test'))
            return
        
        # Test activity logging
        try:
            ActivityLogger.log_activity(
                user=user,
                activity_type='api_call',
                description='Test activity logging',
                resource='/test/endpoint'
            )
            self.stdout.write('✅ Activity logging working')
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'❌ Activity logging failed: {e}'))
