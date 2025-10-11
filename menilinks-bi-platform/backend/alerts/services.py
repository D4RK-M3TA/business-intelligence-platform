"""
Alert generation services for the Menilinks BI Platform
"""
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
from django.db.models import Sum, Count, Avg, Q, F
from django.db import models
from django.contrib.auth.models import User
from .models import Alert, AlertRule
from sales.models import Sale
from projects.models import Project
from churn_prediction.models import ChurnPrediction, ChurnAlert
from utils.date_utils import get_cutoff_date


class AlertGenerationService:
    """Service for generating alerts based on business data"""
    
    def __init__(self):
        self.cutoff_date = get_cutoff_date()
    
    def generate_business_alerts(self):
        """Generate alerts based on business KPIs and thresholds"""
        alerts = []
        
        # Revenue alerts
        alerts.extend(self._generate_revenue_alerts())
        
        # Project alerts
        alerts.extend(self._generate_project_alerts())
        
        # ML Model alerts
        alerts.extend(self._generate_ml_model_alerts())
        
        # Sales alerts
        alerts.extend(self._generate_sales_alerts())
        
        # Expense alerts
        alerts.extend(self._generate_expense_alerts())
        
        # Customer alerts
        alerts.extend(self._generate_customer_alerts())
        
        # Churn alerts
        alerts.extend(self._generate_churn_alerts())
        
        # System alerts
        alerts.extend(self._generate_system_alerts())
        
        # Anomaly detection alerts
        alerts.extend(self._generate_anomaly_detection_alerts())
        
        return alerts
    
    def _generate_revenue_alerts(self):
        """Generate revenue-related alerts based on actual data"""
        alerts = []
        
        # Get actual revenue data within cutoff date
        total_revenue = Sale.objects.filter(
            sale_date__lte=self.cutoff_date
        ).aggregate(total=Sum('revenue'))['total'] or 0
        
        # Get average monthly revenue from actual data
        sale_count = Sale.objects.filter(sale_date__lte=self.cutoff_date).count()
        if sale_count > 0:
            # Calculate average monthly revenue based on actual data
            avg_monthly_revenue = total_revenue / Decimal(str(max(1, sale_count / 30)))  # Rough monthly average
        else:
            avg_monthly_revenue = Decimal('0')
        
        # Set realistic thresholds based on actual data
        if avg_monthly_revenue > 0:
            # Alert if current month revenue is significantly below average
            current_month_start = self.cutoff_date.replace(day=1)
            current_month_revenue = Sale.objects.filter(
                sale_date__gte=current_month_start,
                sale_date__lte=self.cutoff_date
            ).aggregate(total=Sum('revenue'))['total'] or 0
            
            if current_month_revenue < avg_monthly_revenue * Decimal('0.7'):  # 30% below average
                alerts.append({
                    'title': 'Monthly Revenue Below Average',
                    'message': f'Current month revenue (R {current_month_revenue:,.2f}) is 30% below average (R {avg_monthly_revenue:,.2f})',
                    'severity': 'warning',
                    'category': 'Revenue',
                    'source': 'sales_data',
                    'triggered_value': float(current_month_revenue),
                    'expected_value': float(avg_monthly_revenue),
                    'deviation_percentage': float(((current_month_revenue - avg_monthly_revenue) / avg_monthly_revenue) * 100)
                })
        
        # Check for data staleness
        latest_sale = Sale.objects.filter(sale_date__lte=self.cutoff_date).order_by('-sale_date').first()
        if latest_sale:
            days_since_last_sale = (self.cutoff_date - latest_sale.sale_date).days
            if days_since_last_sale > 30:  # No sales for 30+ days
                alerts.append({
                    'title': 'Stale Sales Data',
                    'message': f'No new sales data for {days_since_last_sale} days. Latest sale: {latest_sale.sale_date}',
                    'severity': 'warning',
                    'category': 'System',
                    'source': 'Data Pipeline',
                    'triggered_value': float(days_since_last_sale),
                    'expected_value': 7.0,  # Expect sales within 7 days
                    'deviation_percentage': float(((days_since_last_sale - 7) / 7) * 100)
                })
        
        return alerts
    
    def _generate_project_alerts(self):
        """Generate project-related alerts based on actual data"""
        alerts = []
        
        # Get actual project data within cutoff date
        total_projects = Project.objects.filter(start_date__lte=self.cutoff_date).count()
        
        if total_projects > 0:
            # Calculate average project cost from actual data
            avg_cost = Project.objects.filter(start_date__lte=self.cutoff_date).aggregate(
                avg_cost=Avg('cost_zar')
            )['avg_cost'] or 0
            
            # Set threshold based on actual data (projects above 2x average cost)
            high_cost_threshold = avg_cost * 2 if avg_cost > 0 else Decimal('100000.00')
            
            # Check for high-cost projects in last 30 days before cutoff
            recent_high_cost_projects = Project.objects.filter(
                cost_zar__gte=high_cost_threshold,
                start_date__gte=self.cutoff_date - timedelta(days=30),
                start_date__lte=self.cutoff_date
            ).count()
            
            # Alert if more than 10% of recent projects are high-cost
            recent_total = Project.objects.filter(
                start_date__gte=self.cutoff_date - timedelta(days=30),
                start_date__lte=self.cutoff_date
            ).count()
            
            if recent_total > 0 and recent_high_cost_projects > recent_total * 0.1:
                alerts.append({
                    'title': 'High-Cost Project Concentration',
                    'message': f'{recent_high_cost_projects} of {recent_total} recent projects exceed R {high_cost_threshold:,.2f} (above 2x average)',
                    'severity': 'warning',
                    'category': 'Projects',
                    'source': 'project_data',
                    'triggered_value': float(recent_high_cost_projects),
                    'expected_value': float(recent_total * 0.1),
                    'deviation_percentage': float(((recent_high_cost_projects - (recent_total * 0.1)) / (recent_total * 0.1)) * 100)
                })
        
        # Check for data staleness
        latest_project = Project.objects.filter(start_date__lte=self.cutoff_date).order_by('-start_date').first()
        if latest_project:
            days_since_last_project = (self.cutoff_date - latest_project.start_date).days
            if days_since_last_project > 60:  # No projects for 60+ days
                alerts.append({
                    'title': 'Stale Project Data',
                    'message': f'No new project data for {days_since_last_project} days. Latest project: {latest_project.start_date}',
                    'severity': 'medium',
                    'category': 'System',
                    'source': 'Data Pipeline',
                    'triggered_value': float(days_since_last_project),
                    'expected_value': 14.0,  # Expect projects within 14 days
                    'deviation_percentage': float(((days_since_last_project - 14) / 14) * 100)
                })
        
        return alerts
    
    def _generate_churn_alerts(self):
        """Generate churn-related alerts"""
        alerts = []
        
        # High-risk customers
        high_risk_customers = ChurnPrediction.objects.filter(
            churn_probability__gte=0.7,
            prediction_date__gte=self.cutoff_date - timedelta(days=7)
        ).count()
        
        if high_risk_customers > 10:  # More than 10 high-risk customers
            alerts.append({
                'title': 'High Churn Risk Alert',
                'message': f'{high_risk_customers} customers identified as high churn risk (probability > 70%)',
                'severity': 'critical',
                'category': 'Customer',
                'source': 'Churn Prediction',
                'triggered_value': high_risk_customers,
                'expected_value': 10,
                'deviation_percentage': float(((high_risk_customers - 10) / 10) * 100)
            })
        
        # Unresolved churn alerts
        unresolved_alerts = ChurnAlert.objects.filter(
            is_resolved=False,
            created_at__gte=self.cutoff_date - timedelta(days=7)
        ).count()
        
        if unresolved_alerts > 5:
            alerts.append({
                'title': 'Unresolved Churn Alerts',
                'message': f'{unresolved_alerts} churn alerts remain unresolved for more than 7 days',
                'severity': 'high',
                'category': 'Customer',
                'source': 'Churn Management',
                'triggered_value': unresolved_alerts,
                'expected_value': 5,
                'deviation_percentage': float(((unresolved_alerts - 5) / 5) * 100)
            })
        
        return alerts
    
    def _generate_ml_model_alerts(self):
        """Generate ML model performance alerts"""
        alerts = []
        
        # Check for ML model performance issues
        try:
            from churn_prediction.models import ChurnPrediction
            
            # Get recent predictions
            recent_predictions = ChurnPrediction.objects.filter(
                prediction_date__lte=self.cutoff_date
            ).order_by('-prediction_date')[:100]
            
            if recent_predictions.exists():
                # Check for high churn risk concentration
                high_risk_predictions = recent_predictions.filter(
                    churn_probability__gte=0.7
                ).count()
                
                total_predictions = recent_predictions.count()
                high_risk_percentage = (high_risk_predictions / total_predictions) * 100
                
                if high_risk_percentage > 30:  # More than 30% high risk
                    alerts.append({
                        'title': 'High Churn Risk Concentration',
                        'message': f'{high_risk_percentage:.1f}% of recent customers have high churn risk (≥70%)',
                        'severity': 'warning',
                        'category': 'ML Models',
                        'source': 'churn_model',
                        'triggered_value': float(high_risk_percentage),
                        'expected_value': 20.0,
                        'deviation_percentage': float(((high_risk_percentage - 20) / 20) * 100)
                    })
                
                # Check for model staleness
                latest_prediction = recent_predictions.first()
                if latest_prediction:
                    days_since_prediction = (self.cutoff_date - latest_prediction.prediction_date).days
                    if days_since_prediction > 7:  # No predictions for 7+ days
                        alerts.append({
                            'title': 'ML Model Staleness',
                            'message': f'No new churn predictions for {days_since_prediction} days. Latest: {latest_prediction.prediction_date}',
                            'severity': 'warning',
                            'category': 'ML Models',
                            'source': 'churn_model',
                            'triggered_value': float(days_since_prediction),
                            'expected_value': 1.0,
                            'deviation_percentage': float(((days_since_prediction - 1) / 1) * 100)
                        })
        except ImportError:
            # Churn model not available
            alerts.append({
                'title': 'ML Model Unavailable',
                'message': 'Churn prediction model is not available or not properly configured',
                'severity': 'error',
                'category': 'ML Models',
                'source': 'model_system',
                'triggered_value': 0.0,
                'expected_value': 1.0,
                'deviation_percentage': -100.0
            })
        
        return alerts
    
    def _generate_sales_alerts(self):
        """Generate sales performance alerts"""
        alerts = []
        
        # Check sales conversion rates
        total_sales = Sale.objects.filter(sale_date__lte=self.cutoff_date).count()
        
        if total_sales > 0:
            # Check for sales decline
            current_month_start = self.cutoff_date.replace(day=1)
            current_month_sales = Sale.objects.filter(
                sale_date__gte=current_month_start,
                sale_date__lte=self.cutoff_date
            ).count()
            
            # Calculate average monthly sales
            avg_monthly_sales = total_sales / max(1, (self.cutoff_date - Sale.objects.filter(sale_date__lte=self.cutoff_date).order_by('sale_date').first().sale_date).days / 30)
            
            if current_month_sales < avg_monthly_sales * 0.7:  # 30% below average
                alerts.append({
                    'title': 'Sales Volume Decline',
                    'message': f'Current month sales ({current_month_sales}) are 30% below average ({avg_monthly_sales:.0f})',
                    'severity': 'warning',
                    'category': 'Sales',
                    'source': 'sales_data',
                    'triggered_value': float(current_month_sales),
                    'expected_value': float(avg_monthly_sales),
                    'deviation_percentage': float(((current_month_sales - avg_monthly_sales) / avg_monthly_sales) * 100)
                })
            
            # Check for high-value sales concentration
            high_value_sales = Sale.objects.filter(
                sale_date__lte=self.cutoff_date,
                revenue__gte=50000  # R 50,000+
            ).count()
            
            high_value_percentage = (high_value_sales / total_sales) * 100
            if high_value_percentage > 20:  # More than 20% high-value sales
                alerts.append({
                    'title': 'High-Value Sales Concentration',
                    'message': f'{high_value_percentage:.1f}% of sales are high-value (≥R 50,000)',
                    'severity': 'info',
                    'category': 'Sales',
                    'source': 'sales_analysis',
                    'triggered_value': float(high_value_percentage),
                    'expected_value': 15.0,
                    'deviation_percentage': float(((high_value_percentage - 15) / 15) * 100)
                })
        
        return alerts
    
    def _generate_expense_alerts(self):
        """Generate expense and cost alerts"""
        alerts = []
        
        # Check project cost overruns
        total_projects = Project.objects.filter(start_date__lte=self.cutoff_date).count()
        
        if total_projects > 0:
            # Calculate average project cost
            avg_project_cost = Project.objects.filter(start_date__lte=self.cutoff_date).aggregate(
                avg_cost=Avg('cost_zar')
            )['avg_cost'] or 0
            
            # Check for projects significantly over budget
            over_budget_projects = Project.objects.filter(
                start_date__lte=self.cutoff_date,
                cost_zar__gte=avg_project_cost * 2  # 2x average cost
            ).count()
            
            over_budget_percentage = (over_budget_projects / total_projects) * 100
            if over_budget_percentage > 15:  # More than 15% over budget
                alerts.append({
                    'title': 'Project Cost Overrun Alert',
                    'message': f'{over_budget_percentage:.1f}% of projects are significantly over budget (≥2x average)',
                    'severity': 'warning',
                    'category': 'Expenses',
                    'source': 'project_costs',
                    'triggered_value': float(over_budget_percentage),
                    'expected_value': 10.0,
                    'deviation_percentage': float(((over_budget_percentage - 10) / 10) * 100)
                })
            
            # Check for delayed projects
            delayed_projects = Project.objects.filter(
                start_date__lte=self.cutoff_date,
                status__in=['in_progress', 'delayed']
            ).count()
            
            delayed_percentage = (delayed_projects / total_projects) * 100
            if delayed_percentage > 25:  # More than 25% delayed
                alerts.append({
                    'title': 'High Project Delay Rate',
                    'message': f'{delayed_percentage:.1f}% of projects are delayed or in progress beyond expected timeline',
                    'severity': 'warning',
                    'category': 'Expenses',
                    'source': 'project_management',
                    'triggered_value': float(delayed_percentage),
                    'expected_value': 15.0,
                    'deviation_percentage': float(((delayed_percentage - 15) / 15) * 100)
                })
        
        return alerts
    
    def _generate_customer_alerts(self):
        """Generate customer-related alerts"""
        alerts = []
        
        # Check customer acquisition trends
        total_sales = Sale.objects.filter(sale_date__lte=self.cutoff_date).count()
        
        if total_sales > 0:
            # Check for new customer acquisition decline
            current_month_start = self.cutoff_date.replace(day=1)
            current_month_customers = Sale.objects.filter(
                sale_date__gte=current_month_start,
                sale_date__lte=self.cutoff_date
            ).values('customer').distinct().count()
            
            # Calculate average monthly new customers
            avg_monthly_customers = total_sales / max(1, (self.cutoff_date - Sale.objects.filter(sale_date__lte=self.cutoff_date).order_by('sale_date').first().sale_date).days / 30)
            
            if current_month_customers < avg_monthly_customers * 0.6:  # 40% below average
                alerts.append({
                    'title': 'Customer Acquisition Decline',
                    'message': f'New customer acquisition ({current_month_customers}) is 40% below average ({avg_monthly_customers:.0f})',
                    'severity': 'critical',
                    'category': 'Customer',
                    'source': 'customer_analytics',
                    'triggered_value': float(current_month_customers),
                    'expected_value': float(avg_monthly_customers),
                    'deviation_percentage': float(((current_month_customers - avg_monthly_customers) / avg_monthly_customers) * 100)
                })
        
        return alerts
    
    def _generate_system_alerts(self):
        """Generate system-related alerts"""
        alerts = []
        
        # Check for data quality issues
        total_sales = Sale.objects.filter(sale_date__lte=self.cutoff_date).count()
        total_projects = Project.objects.filter(start_date__lte=self.cutoff_date).count()
        
        # Alert if data volume is unusually low
        if total_sales < 10:  # Less than 10 sales records
            alerts.append({
                'title': 'Low Sales Data Volume',
                'message': f'Only {total_sales} sales records found. Consider data import or pipeline check.',
                'severity': 'warning',
                'category': 'System',
                'source': 'Data Quality',
                'triggered_value': float(total_sales),
                'expected_value': 50.0,
                'deviation_percentage': float(((total_sales - 50) / 50) * 100)
            })
        
        if total_projects < 5:  # Less than 5 project records
            alerts.append({
                'title': 'Low Project Data Volume',
                'message': f'Only {total_projects} project records found. Consider data import or pipeline check.',
                'severity': 'warning',
                'category': 'System',
                'source': 'Data Quality',
                'triggered_value': float(total_projects),
                'expected_value': 20.0,
                'deviation_percentage': float(((total_projects - 20) / 20) * 100)
            })
        
        # Check for data consistency
        sales_without_revenue = Sale.objects.filter(
            sale_date__lte=self.cutoff_date,
            revenue__isnull=True
        ).count()
        
        if sales_without_revenue > 0:
            alerts.append({
                'title': 'Data Quality Issue',
                'message': f'{sales_without_revenue} sales records have missing revenue data.',
                'severity': 'medium',
                'category': 'System',
                'source': 'Data Quality',
                'triggered_value': float(sales_without_revenue),
                'expected_value': 0.0,
                'deviation_percentage': 100.0 if sales_without_revenue > 0 else 0.0
            })
        
        return alerts
    
    def _generate_anomaly_detection_alerts(self):
        """Generate alerts based on anomaly detection events and data quality issues"""
        alerts = []
        
        # Check for recent file upload rejections due to anomalies
        from django.utils import timezone
        from datetime import timedelta
        
        # Get recent project data with potential issues
        recent_projects = Project.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7)
        )
        
        # Check for negative cost values (anomaly we've been detecting)
        negative_cost_projects = recent_projects.filter(
            cost_zar__lt=0
        ).count()
        
        if negative_cost_projects > 0:
            alerts.append({
                'title': 'Data Quality Alert: Negative Cost Values Detected',
                'message': f'{negative_cost_projects} project(s) have negative cost values. This indicates data quality issues that need immediate attention.',
                'severity': 'critical',
                'category': 'Data Quality',
                'source': 'Anomaly Detection',
                'triggered_value': float(negative_cost_projects),
                'expected_value': 0.0,
                'deviation_percentage': 100.0
            })
        
        # Check for sales with negative values
        negative_revenue_sales = Sale.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7),
            revenue__lt=0
        ).count()
        
        if negative_revenue_sales > 0:
            alerts.append({
                'title': 'Data Quality Alert: Negative Revenue Values',
                'message': f'{negative_revenue_sales} sales record(s) have negative revenue values. This requires immediate data correction.',
                'severity': 'critical',
                'category': 'Data Quality',
                'source': 'Anomaly Detection',
                'triggered_value': float(negative_revenue_sales),
                'expected_value': 0.0,
                'deviation_percentage': 100.0
            })
        
        # Check for date ordering issues
        invalid_date_projects = Project.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7),
            start_date__gt=F('end_date')
        ).count()
        
        if invalid_date_projects > 0:
            alerts.append({
                'title': 'Data Quality Alert: Invalid Date Ordering',
                'message': f'{invalid_date_projects} project(s) have start dates after end dates. This indicates data entry errors.',
                'severity': 'high',
                'category': 'Data Quality',
                'source': 'Anomaly Detection',
                'triggered_value': float(invalid_date_projects),
                'expected_value': 0.0,
                'deviation_percentage': 100.0
            })
        
        # Check for missing critical data
        projects_without_costs = Project.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7),
            cost_zar__isnull=True
        ).count()
        
        if projects_without_costs > 5:  # Threshold for missing cost data
            alerts.append({
                'title': 'Data Completeness Alert: Missing Cost Data',
                'message': f'{projects_without_costs} project(s) are missing cost information. This affects financial reporting accuracy.',
                'severity': 'medium',
                'category': 'Data Quality',
                'source': 'Anomaly Detection',
                'triggered_value': float(projects_without_costs),
                'expected_value': 0.0,
                'deviation_percentage': 100.0
            })
        
        # Check for unusually high cost values (potential data entry errors)
        high_cost_projects = Project.objects.filter(
            created_at__gte=timezone.now() - timedelta(days=7),
            cost_zar__gt=1000000  # Over 1 million ZAR
        ).count()
        
        if high_cost_projects > 0:
            alerts.append({
                'title': 'Data Validation Alert: Unusually High Project Costs',
                'message': f'{high_cost_projects} project(s) have costs exceeding 1M ZAR. Please verify these values are correct.',
                'severity': 'warning',
                'category': 'Data Quality',
                'source': 'Anomaly Detection',
                'triggered_value': float(high_cost_projects),
                'expected_value': 0.0,
                'deviation_percentage': 100.0
            })
        
        # Check for recent data ingestion activity
        from django.db.models import Count
        recent_uploads = Project.objects.filter(
            created_at__gte=timezone.now() - timedelta(hours=24)
        ).count()
        
        if recent_uploads > 0:
            alerts.append({
                'title': 'Data Ingestion Activity',
                'message': f'{recent_uploads} new project record(s) were added in the last 24 hours. Data quality checks are recommended.',
                'severity': 'info',
                'category': 'System',
                'source': 'Data Ingestion',
                'triggered_value': float(recent_uploads),
                'expected_value': 0.0,
                'deviation_percentage': 0.0
            })
        
        return alerts
    
    def create_alert_instances(self, alerts_data):
        """Create Alert instances in the database with proper timestamps"""
        created_alerts = []
        
        # Get or create a default alert rule for system-generated alerts
        # Get the first superuser or create a system user
        from django.contrib.auth.models import User
        system_user = User.objects.filter(is_superuser=True).first()
        if not system_user:
            system_user = User.objects.create_user(
                username='system',
                email='system@menilinks.com',
                password='system_password',
                is_staff=True
            )
        
        default_rule, created = AlertRule.objects.get_or_create(
            name='System Generated Alerts',
            defaults={
                'description': 'Default rule for system-generated alerts',
                'alert_type': 'custom',
                'severity': 'info',
                'data_source': 'system',
                'field_name': 'auto_generated',
                'condition_type': 'equals',
                'is_enabled': True,
                'created_by': system_user
            }
        )
        
        for alert_data in alerts_data:
            # Check if similar alert already exists (avoid duplicates)
            existing_alert = Alert.objects.filter(
                title=alert_data['title'],
                status='active',
                triggered_at__gte=timezone.now() - timedelta(hours=24)
            ).first()
            
            if not existing_alert:
                # Convert values to proper decimal format
                triggered_value = alert_data.get('triggered_value')
                expected_value = alert_data.get('expected_value')
                deviation_percentage = alert_data.get('deviation_percentage')
                
                if triggered_value is not None:
                    triggered_value = Decimal(str(round(triggered_value, 2)))
                if expected_value is not None:
                    expected_value = Decimal(str(round(expected_value, 2)))
                if deviation_percentage is not None:
                    # Limit deviation percentage to reasonable range (-999.99 to 999.99)
                    deviation_percentage = max(-999.99, min(999.99, deviation_percentage))
                    deviation_percentage = Decimal(str(round(deviation_percentage, 2)))
                
                # Create timestamp with current time, spaced 30 minutes apart
                base_timestamp = timezone.now() - timedelta(
                    minutes=len(created_alerts) * 30  # Space alerts 30 minutes apart
                )
                
                alert = Alert.objects.create(
                    rule=default_rule,
                    title=alert_data['title'],
                    message=alert_data['message'],
                    severity=alert_data['severity'],
                    triggered_value=triggered_value,
                    expected_value=expected_value,
                    deviation_percentage=deviation_percentage,
                    context_data={
                        'category': alert_data.get('category', 'General'),
                        'source': alert_data.get('source', 'System')
                    },
                    triggered_at=base_timestamp,
                    status='active'
                )
                created_alerts.append(alert)
        
        return created_alerts


class AlertSummaryService:
    """Service for generating alert summaries and statistics"""
    
    def get_alert_summary(self):
        """Get summary of all alerts"""
        active_alerts = Alert.objects.filter(status='active')
        acknowledged_alerts = Alert.objects.filter(status='acknowledged')
        resolved_alerts = Alert.objects.filter(status='resolved')
        
        return {
            'total_active': active_alerts.count(),
            'total_acknowledged': acknowledged_alerts.count(),
            'total_resolved': resolved_alerts.count(),
            'critical_count': active_alerts.filter(severity='critical').count(),
            'high_count': active_alerts.filter(severity='high').count(),
            'warning_count': active_alerts.filter(severity='warning').count(),
            'medium_count': active_alerts.filter(severity='medium').count(),
            'info_count': active_alerts.filter(severity='info').count(),
            'unacknowledged_count': active_alerts.filter(acknowledged_by__isnull=True).count(),
            'by_category': self._get_alerts_by_category(active_alerts),
            'by_severity': self._get_alerts_by_severity(active_alerts),
            'recent_alerts': self._get_recent_alerts(active_alerts)
        }
    
    def _get_alerts_by_category(self, alerts):
        """Get alerts grouped by category"""
        categories = {}
        for alert in alerts:
            category = alert.context_data.get('category', 'General')
            categories[category] = categories.get(category, 0) + 1
        return categories
    
    def _get_alerts_by_severity(self, alerts):
        """Get alerts grouped by severity"""
        severities = {}
        for alert in alerts:
            severities[alert.severity] = severities.get(alert.severity, 0) + 1
        return severities
    
    def _get_recent_alerts(self, alerts, limit=10):
        """Get recent alerts"""
        recent_alerts = alerts.order_by('-triggered_at')[:limit]
        return [
            {
                'id': str(alert.id),
                'title': alert.title,
                'message': alert.message,
                'severity': alert.severity,
                'status': alert.status,
                'triggered_at': alert.triggered_at.isoformat() if alert.triggered_at else None,
                'category': alert.context_data.get('category', 'General') if alert.context_data else 'General'
            }
            for alert in recent_alerts
        ]
