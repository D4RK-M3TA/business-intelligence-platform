"""
Unified Analytics Service
Consolidates dashboard and analytics calculations to ensure data consistency
"""
from django.db.models import Sum, Count, Avg, Max
from datetime import timedelta
from utils.date_utils import get_cutoff_date
from sales.models import Sale, Expense
from projects.models import Project


class UnifiedAnalyticsService:
    """Unified service for all analytics and dashboard calculations"""
    
    def __init__(self):
        self.cutoff_date = get_cutoff_date()
    
    def get_kpi_data(self, time_range='90d'):
        """Get unified KPI data for both dashboard and analytics endpoints"""
        # Calculate date range using consistent logic
        if time_range == '1d':
            start_date = self.cutoff_date - timedelta(days=1)
        elif time_range == '7d':
            start_date = self.cutoff_date - timedelta(days=7)
        elif time_range == '30d':
            start_date = self.cutoff_date - timedelta(days=30)
        elif time_range == '90d':
            start_date = self.cutoff_date - timedelta(days=90)
        elif time_range == '6m':
            start_date = self.cutoff_date - timedelta(days=180)
        elif time_range == '1y':
            start_date = self.cutoff_date - timedelta(days=365)
        elif time_range == 'custom':
            start_date = self.cutoff_date - timedelta(days=90)
        else:
            start_date = self.cutoff_date - timedelta(days=90)
        
        # Get sales data using consistent logic
        recent_sales = Sale.objects.filter(
            sale_date__gte=start_date,
            sale_date__lte=self.cutoff_date
        )
        
        # Get project data using consistent logic
        recent_projects = Project.objects.filter(
            start_date__gte=start_date,
            start_date__lte=self.cutoff_date
        )
        
        # Calculate KPIs using consistent logic
        total_revenue = recent_sales.aggregate(total=Sum('revenue'))['total'] or 0
        total_profit = recent_sales.aggregate(total=Sum('expenses__net_profit'))['total'] or 0
        total_quantity = recent_sales.aggregate(total=Sum('quantity_kg'))['total'] or 0
        active_projects = Project.objects.filter(status__in=['active', 'planning']).count()
        avg_processing_time = recent_projects.aggregate(avg_duration=Avg('duration_days'))['avg_duration'] or 0
        
        # Calculate profit margin
        profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
        
        # Calculate previous period for comparison
        period_days = (self.cutoff_date - start_date).days
        previous_start_date = start_date - timedelta(days=period_days)
        previous_end_date = start_date - timedelta(days=1)
        
        previous_sales = Sale.objects.filter(
            sale_date__gte=previous_start_date,
            sale_date__lte=previous_end_date
        )
        previous_revenue = previous_sales.aggregate(total=Sum('revenue'))['total'] or 0
        previous_quantity = previous_sales.aggregate(total=Sum('quantity_kg'))['total'] or 0
        previous_projects = Project.objects.filter(
            start_date__gte=previous_start_date,
            start_date__lte=previous_end_date,
            status__in=['active', 'planning']
        ).count()
        
        # Calculate percentage changes
        revenue_change = self._calculate_percentage_change(previous_revenue, total_revenue)
        quantity_change = self._calculate_percentage_change(previous_quantity, total_quantity)
        projects_change = self._calculate_absolute_change(previous_projects, active_projects)
        
        # Get material distribution
        material_distribution = recent_sales.values('material_status').annotate(
            count=Count('id'),
            total_revenue=Sum('revenue')
        )
        
        # Get project status distribution
        project_status_distribution = Project.objects.values('status').annotate(
            count=Count('id')
        )
        
        # Get cost breakdown
        cost_breakdown = recent_sales.aggregate(
            labor=Sum('expenses__labor_expense') or 0,
            utilities=Sum('expenses__utilities_expense') or 0,
            maintenance=Sum('expenses__maintenance_expense') or 0,
            chemicals=Sum('expenses__chemicals_expense') or 0,
            admin=Sum('expenses__admin_expense') or 0
        )
        
        # Calculate revenue trend
        revenue_trend = []
        for i in range(12):  # Show 12 months
            month_start = self.cutoff_date.replace(day=1) - timedelta(days=30*i)
            month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            month_revenue = Sale.objects.filter(
                sale_date__gte=month_start,
                sale_date__lte=month_end
            ).aggregate(total=Sum('revenue'))['total'] or 0
            
            revenue_trend.append({
                'date': month_start.strftime('%Y-%m'),
                'value': float(month_revenue)
            })
        
        revenue_trend.reverse()  # Show oldest to newest
        
        return {
            'total_revenue': total_revenue,
            'total_profit': total_profit,
            'total_quantity': total_quantity,
            'active_projects': active_projects,
            'avg_processing_time': avg_processing_time,
            'profit_margin': profit_margin,
            'revenue_change': revenue_change,
            'quantity_change': quantity_change,
            'projects_change': projects_change,
            'material_distribution': material_distribution,
            'project_status_distribution': project_status_distribution,
            'cost_breakdown': cost_breakdown,
            'revenue_trend': revenue_trend,
            'date_range': {
                'start': start_date,
                'end': self.cutoff_date
            }
        }
    
    def _calculate_percentage_change(self, previous_value, current_value):
        """Calculate percentage change between two values"""
        if previous_value == 0:
            return '+100.0%' if current_value > 0 else '0.0%'
        
        change = ((current_value - previous_value) / previous_value) * 100
        return f'{change:+.1f}%'
    
    def _calculate_absolute_change(self, previous_value, current_value):
        """Calculate absolute change between two values"""
        change = current_value - previous_value
        return f'{change:+d}'
    
    def get_dashboard_format(self, time_range='90d'):
        """Get data in dashboard format"""
        data = self.get_kpi_data(time_range)
        
        return {
            'totalRevenue': {
                'value': f'R{data["total_revenue"]:,.0f}',
                'change': data['revenue_change'],
                'changeType': 'positive' if data['revenue_change'].startswith('+') else 'negative'
            },
            'chromeProcessed': {
                'value': f'{data["total_quantity"]:,.0f} kg',
                'change': data['quantity_change'],
                'changeType': 'positive' if data['quantity_change'].startswith('+') else 'negative'
            },
            'activeProjects': {
                'value': str(data['active_projects']),
                'change': data['projects_change'],
                'changeType': 'positive' if data['projects_change'].startswith('+') else 'negative'
            },
            'avgProcessingTime': {
                'value': f'{data["avg_processing_time"]:.1f} days',
                'change': '-0.8 days',  # Mock for now
                'changeType': 'positive'  # For processing time, a decrease (negative change) is actually positive
            },
            'cards': [
                {
                    'id': 1,
                    'title': 'Profit Margin',
                    'value': f'{data["profit_margin"]:.1f}%',
                    'change': self._calculate_profit_margin_change(data),
                    'changeType': 'positive' if self._calculate_profit_margin_change(data).startswith('+') else 'negative',
                    'icon': 'trending-up'
                },
                {
                    'id': 2,
                    'title': 'Customer Satisfaction',
                    'value': '4.8/5',
                    'change': '+0.2',
                    'changeType': 'positive',
                    'icon': 'star'
                },
                {
                    'id': 3,
                    'title': 'Cost Efficiency',
                    'value': f'{((data["total_revenue"] - data["total_profit"]) / data["total_revenue"] * 100) if data["total_revenue"] > 0 else 0:.1f}%',
                    'change': '+2.1%',
                    'changeType': 'positive',
                    'icon': 'dollar-sign'
                }
            ],
            'revenueTrend': data['revenue_trend'],
            'productionData': [
                {'category': item['material_status'] or 'Unknown', 'value': float(item['count'] or 0)}
                for item in data['material_distribution']
            ],
            'costBreakdown': [
                {'category': 'Labor', 'value': float(data['cost_breakdown']['labor'] or 0)},
                {'category': 'Utilities', 'value': float(data['cost_breakdown']['utilities'] or 0)},
                {'category': 'Maintenance', 'value': float(data['cost_breakdown']['maintenance'] or 0)},
                {'category': 'Chemicals', 'value': float(data['cost_breakdown']['chemicals'] or 0)},
                {'category': 'Admin', 'value': float(data['cost_breakdown']['admin'] or 0)}
            ],
            'projectStatus': [
                {'status': (item['status'] or 'Unknown').title(), 'value': item['count'] or 0}
                for item in data['project_status_distribution']
            ],
            'recentAlerts': [
                {
                    'id': 1,
                    'title': 'High Cost Alert',
                    'description': 'Project MLK-PJ-1001 exceeded budget by 15%',
                    'severity': 'high',
                    'time': '2 hours ago'
                },
                {
                    'id': 2,
                    'title': 'Equipment Maintenance',
                    'description': 'Crusher #3 requires scheduled maintenance',
                    'severity': 'medium',
                    'time': '4 hours ago'
                },
                {
                    'id': 3,
                    'title': 'Quality Check',
                    'description': 'Batch #2024-001 passed quality inspection',
                    'severity': 'low',
                    'time': '6 hours ago'
                }
            ]
        }
    
    def get_analytics_format(self, time_range='90d'):
        """Get data in analytics format"""
        data = self.get_kpi_data(time_range)
        
        return {
            'kpi_summary': {
                'total_revenue': {
                    'value': data['total_revenue'],
                    'formatted': f'R{data["total_revenue"]:,.0f}',
                    'unit': 'ZAR'
                },
                'total_profit': {
                    'value': data['total_profit'],
                    'formatted': f'R{data["total_profit"]:,.0f}',
                    'unit': 'ZAR'
                },
                'profit_margin': {
                    'value': data['profit_margin'],
                    'formatted': f'{data["profit_margin"]:.1f}%',
                    'unit': 'percentage'
                },
                'chrome_processed': {
                    'value': data['total_quantity'],
                    'formatted': f'{data["total_quantity"]:,.0f} kg',
                    'unit': 'kg'
                },
                'active_projects': {
                    'value': data['active_projects'],
                    'formatted': str(data['active_projects']),
                    'unit': 'count'
                },
                'avg_processing_time': {
                    'value': data['avg_processing_time'],
                    'formatted': f'{data["avg_processing_time"]:.1f} days',
                    'unit': 'days'
                },
                'material_distribution': [
                    {
                        'material_status': item['material_status'],
                        'count': item['count'],
                        'total_revenue': item['total_revenue']
                    }
                    for item in data['material_distribution']
                ],
                'project_status_distribution': [
                    {
                        'status': item['status'],
                        'count': item['count']
                    }
                    for item in data['project_status_distribution']
                ],
                'cost_breakdown': data['cost_breakdown'],
                'time_range': time_range,
                'date_range': {
                    'start': data['date_range']['start'].strftime('%Y-%m-%d'),
                    'end': data['date_range']['end'].strftime('%Y-%m-%d')
                }
            }
        }
    
    def _calculate_profit_margin_change(self, data):
        """Calculate profit margin change (mock for now)"""
        return '-15.4%'

