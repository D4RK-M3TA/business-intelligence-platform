"""
Real-time alert service for immediate alert creation during anomaly detection
"""
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Alert, AlertRule
from decimal import Decimal


class RealtimeAlertService:
    """Service for creating real-time alerts during anomaly detection"""
    
    def __init__(self):
        self.system_user = self._get_system_user()
        self.anomaly_rule = self._get_or_create_anomaly_rule()
    
    def _get_system_user(self):
        """Get or create system user for alerts"""
        user = User.objects.filter(is_superuser=True).first()
        if not user:
            user = User.objects.create_user(
                username='system',
                email='system@menilinks.com',
                password='system_password',
                is_staff=True
            )
        return user
    
    def _get_or_create_anomaly_rule(self):
        """Get or create alert rule for anomaly detection alerts"""
        rule, created = AlertRule.objects.get_or_create(
            name='Real-time Anomaly Detection',
            defaults={
                'description': 'Real-time alerts for anomaly detection during file uploads',
                'alert_type': 'custom',
                'severity': 'critical',
                'data_source': 'anomaly_detection',
                'field_name': 'realtime_anomaly',
                'condition_type': 'equals',
                'is_enabled': True,
                'created_by': self.system_user
            }
        )
        return rule
    
    def create_anomaly_detected_alert(self, filename, anomaly_details, risk_score=100.0):
        """Create alert when anomalies are detected in uploaded file"""
        try:
            # Create detailed message
            anomaly_count = len(anomaly_details)
            details_text = "; ".join(anomaly_details[:3])  # Show first 3 details
            if len(anomaly_details) > 3:
                details_text += f" and {len(anomaly_details) - 3} more issues"
            
            message = f"File '{filename}' rejected due to {anomaly_count} anomaly(ies): {details_text}"
            
            # Determine severity based on risk score
            if risk_score >= 100:
                severity = 'critical'
            elif risk_score >= 80:
                severity = 'high'
            elif risk_score >= 60:
                severity = 'medium'
            else:
                severity = 'warning'
            
            # Create alert
            alert = Alert.objects.create(
                rule=self.anomaly_rule,
                title=f"🚨 Anomaly Detected: {filename}",
                message=message,
                severity=severity,
                triggered_value=Decimal(str(anomaly_count)),
                expected_value=Decimal('0.0'),
                deviation_percentage=Decimal('100.0'),
                context_data={
                    'category': 'Data Quality',
                    'source': 'Real-time Anomaly Detection',
                    'filename': filename,
                    'anomaly_details': anomaly_details,
                    'risk_score': risk_score,
                    'alert_type': 'file_rejection'
                },
                triggered_at=timezone.now(),
                status='active'
            )
            
            return alert
            
        except Exception as e:
            print(f"Error creating anomaly alert: {e}")
            return None
    
    def create_file_upload_success_alert(self, filename, file_size, categorization):
        """Create alert when file is successfully uploaded and processed"""
        try:
            # Create success message
            category = categorization.get('predicted_category', 'unknown')
            confidence = categorization.get('confidence', 0)
            
            message = f"File '{filename}' ({file_size:.2f} MB) successfully uploaded and categorized as '{category}' (confidence: {confidence:.1%})"
            
            # Create alert
            alert = Alert.objects.create(
                rule=self.anomaly_rule,
                title=f"✅ File Uploaded: {filename}",
                message=message,
                severity='info',
                triggered_value=Decimal(str(file_size)),
                expected_value=Decimal('0.0'),
                deviation_percentage=Decimal('0.0'),
                context_data={
                    'category': 'System',
                    'source': 'File Upload',
                    'filename': filename,
                    'file_size': file_size,
                    'categorization': categorization,
                    'alert_type': 'file_upload_success'
                },
                triggered_at=timezone.now(),
                status='active'
            )
            
            return alert
            
        except Exception as e:
            print(f"Error creating upload success alert: {e}")
            return None
    
    def create_data_quality_alert(self, filename, quality_issues):
        """Create alert for data quality issues found during processing"""
        try:
            issue_count = len(quality_issues)
            message = f"Data quality issues detected in '{filename}': {', '.join(quality_issues[:2])}"
            if len(quality_issues) > 2:
                message += f" and {len(quality_issues) - 2} more issues"
            
            # Create alert
            alert = Alert.objects.create(
                rule=self.anomaly_rule,
                title=f"⚠️ Data Quality Issues: {filename}",
                message=message,
                severity='warning',
                triggered_value=Decimal(str(issue_count)),
                expected_value=Decimal('0.0'),
                deviation_percentage=Decimal('100.0'),
                context_data={
                    'category': 'Data Quality',
                    'source': 'Data Quality Check',
                    'filename': filename,
                    'quality_issues': quality_issues,
                    'alert_type': 'data_quality'
                },
                triggered_at=timezone.now(),
                status='active'
            )
            
            return alert
            
        except Exception as e:
            print(f"Error creating data quality alert: {e}")
            return None
    
    def create_system_alert(self, title, message, severity='info', category='System'):
        """Create general system alert"""
        try:
            alert = Alert.objects.create(
                rule=self.anomaly_rule,
                title=title,
                message=message,
                severity=severity,
                context_data={
                    'category': category,
                    'source': 'System',
                    'alert_type': 'system'
                },
                triggered_at=timezone.now(),
                status='active'
            )
            
            return alert
            
        except Exception as e:
            print(f"Error creating system alert: {e}")
            return None

