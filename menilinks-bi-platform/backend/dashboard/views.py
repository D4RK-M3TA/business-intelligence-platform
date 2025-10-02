from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView
from django.db.models import Sum, Avg, Count, Q, Max
from django.utils import timezone
from datetime import timedelta, datetime
from .models import Dashboard, Widget, DashboardWidget, KPI, Alert, AlertInstance, Report, ReportInstance
from .serializers import (
    DashboardSerializer, WidgetSerializer, DashboardWidgetSerializer, 
    KPISerializer, AlertSerializer, AlertInstanceSerializer, 
    ReportSerializer, ReportInstanceSerializer
)
from sales.models import Sale, Expense
from projects.models import Project
from utils.date_utils import get_cutoff_date, filter_data_by_cutoff
from analytics.services import UnifiedAnalyticsService


# Specific API views for frontend dashboard
class DashboardKPIsView(APIView):
    permission_classes = []  # Temporarily remove authentication for testing
    
    def get(self, request):
        """Get KPIs for the dashboard using unified analytics service"""
        try:
            time_range = request.GET.get('timeRange', '90d')
            service = UnifiedAnalyticsService()
            kpis = service.get_dashboard_format(time_range)
            return Response(kpis)
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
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
    
    def _calculate_time_change(self, avg_time):
        """Calculate time change (mock for now)"""
        return '-0.8 days'
    
    def _calculate_profit_margin_change(self, previous_sales, current_sales):
        """Calculate profit margin change"""
        previous_profit = previous_sales.aggregate(total=Sum('expenses__net_profit'))['total'] or 0
        previous_revenue = previous_sales.aggregate(total=Sum('revenue'))['total'] or 0
        
        current_profit = current_sales.aggregate(total=Sum('expenses__net_profit'))['total'] or 0
        current_revenue = current_sales.aggregate(total=Sum('revenue'))['total'] or 0
        
        if previous_revenue == 0 or current_revenue == 0:
            return '+0.0%'
        
        previous_margin = (previous_profit / previous_revenue) * 100
        current_margin = (current_profit / current_revenue) * 100
        
        change = current_margin - previous_margin
        return f'{change:+.1f}%'


class DashboardWidgetsView(APIView):
    permission_classes = []  # Temporarily remove authentication for testing
    
    def get(self, request):
        """Get widgets for the dashboard using real data"""
        time_range = request.GET.get('timeRange', '90d')
        
        # Get the most recent date from the database to use as end_date
        from sales.models import Sale
        from projects.models import Project
        
        # Find the most recent date from both sales and projects (respecting configured cutoff date)
        cutoff_date = get_cutoff_date()
        latest_sale_date = Sale.objects.filter(
            sale_date__lte=cutoff_date
        ).aggregate(max_date=Max('sale_date'))['max_date']
        latest_project_date = Project.objects.filter(
            start_date__lte=cutoff_date
        ).aggregate(max_date=Max('start_date'))['max_date']
        
        # Use the most recent date that has actual data for the time range calculation
        # This ensures we don't look for sales data in periods where no sales exist
        if latest_sale_date and latest_project_date:
            # Use the earlier of the two dates to ensure we have data for both sales and projects
            end_date = min(latest_sale_date, latest_project_date)
        elif latest_sale_date:
            end_date = latest_sale_date
        elif latest_project_date:
            end_date = latest_project_date
        else:
            end_date = cutoff_date  # Use cutoff date as fallback
        
        # Calculate date range based on the most recent data
        if time_range == '1d':
            start_date = end_date - timedelta(days=1)
        elif time_range == '7d':
            start_date = end_date - timedelta(days=7)
        elif time_range == '30d':
            start_date = end_date - timedelta(days=30)
        elif time_range == '90d':
            start_date = end_date - timedelta(days=90)
        elif time_range == '1y':
            start_date = end_date - timedelta(days=365)
        else:
            start_date = end_date - timedelta(days=90)  # Default to 90 days
        
        # Get real sales data
        recent_sales = Sale.objects.filter(
            sale_date__gte=start_date,
            sale_date__lte=end_date
        )
        
        # Calculate revenue trend (last 12 months to show both 2024 and 2025 data)
        # Use project end date for trend calculation to extend into 2025
        trend_end_date = latest_project_date if latest_project_date else end_date
        revenue_trend = []
        for i in range(12):  # Show 12 months instead of 6
            month_start = trend_end_date.replace(day=1) - timedelta(days=30*i)
            month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            # Get sales revenue for the month
            month_revenue = Sale.objects.filter(
                sale_date__gte=month_start,
                sale_date__lte=month_end
            ).aggregate(total=Sum('revenue'))['total'] or 0
            
            # If no sales data for 2025, use project costs as proxy for revenue
            if month_revenue == 0 and month_start.year >= 2025:
                month_revenue = Project.objects.filter(
                    start_date__gte=month_start,
                    start_date__lte=month_end
                ).aggregate(total=Sum('cost_zar'))['total'] or 0
            
            revenue_trend.append({
                'date': month_start.strftime('%Y-%m'),
                'value': float(month_revenue)
            })
        
        revenue_trend.reverse()
        
        # Get material status distribution
        material_distribution = recent_sales.values('material_status').annotate(
            count=Count('id')
        )
        
        # Get cost breakdown from expenses
        cost_breakdown = recent_sales.aggregate(
            labor=Sum('expenses__labor_expense') or 0,
            utilities=Sum('expenses__utilities_expense') or 0,
            maintenance=Sum('expenses__maintenance_expense') or 0,
            chemicals=Sum('expenses__chemicals_expense') or 0,
            admin=Sum('expenses__admin_expense') or 0
        )
        
        widgets = [
            {
                'id': 1,
                'title': 'Revenue Chart',
                'type': 'line',
                'data': revenue_trend,
                'config': {
                    'xAxis': 'date',
                    'yAxis': 'value',
                    'color': '#3B82F6'
                }
            },
            {
                'id': 2,
                'title': 'Production Overview',
                'type': 'bar',
                'data': [
                    {'category': item['material_status'], 'value': float(item['count'])}
                    for item in material_distribution
                ],
                'config': {
                    'xAxis': 'category',
                    'yAxis': 'value',
                    'colors': ['#10B981', '#F59E0B', '#EF4444']
                }
            },
            {
                'id': 3,
                'title': 'Cost Breakdown',
                'type': 'pie',
                'data': [
                    {'category': 'Labor', 'value': float(cost_breakdown['labor'] or 0)},
                    {'category': 'Utilities', 'value': float(cost_breakdown['utilities'] or 0)},
                    {'category': 'Maintenance', 'value': float(cost_breakdown['maintenance'] or 0)},
                    {'category': 'Chemicals', 'value': float(cost_breakdown['chemicals'] or 0)},
                    {'category': 'Admin', 'value': float(cost_breakdown['admin'] or 0)}
                ],
                'config': {
                    'colors': ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6']
                }
            }
        ]
        
        return Response(widgets)


class DashboardDashboardsView(APIView):
    permission_classes = []  # Temporarily remove authentication for testing
    
    def get(self, request):
        """Get available dashboards"""
        dashboards = [
            {
                'id': 1,
                'name': 'Main Dashboard',
                'description': 'Overview of key business metrics',
                'isDefault': True,
                'widgets': [1, 2, 3]
            },
            {
                'id': 2,
                'name': 'Operations Dashboard',
                'description': 'Production and operational metrics',
                'isDefault': False,
                'widgets': [2, 3]
            },
            {
                'id': 3,
                'name': 'Financial Dashboard',
                'description': 'Revenue, costs, and profitability',
                'isDefault': False,
                'widgets': [1, 3]
            }
        ]
        
        return Response(dashboards)


# Dashboard Management Views
class CloneDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'dashboard cloned', 'dashboard_id': pk})


class ShareDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'dashboard shared', 'dashboard_id': pk})


class ExportDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'export_data': {}, 'dashboard_id': pk})


class ImportDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'dashboard imported', 'dashboard_id': pk})


# Widget Management Views
class ConfigureWidgetView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'widget configured', 'widget_id': pk})


class WidgetDataView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'widget_data': {}, 'widget_id': pk})


class RefreshWidgetView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'widget refreshed', 'widget_id': pk})


# Dashboard Templates Views
class DashboardTemplatesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'templates': []})


class ApplyTemplateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'template applied', 'template_id': pk})


class CustomizeTemplateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'template customized', 'template_id': pk})


# Dashboard Analytics Views
class DashboardUsageView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'usage_analytics': {}})


class DashboardPerformanceView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'performance_analytics': {}})


class PopularDashboardsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'popular_dashboards': []})


# Real-time Dashboard Views
class RealtimeUpdatesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'realtime_updates': []})


class SubscribeToUpdatesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'subscribed to updates'})


# Dashboard Permissions Views
class DashboardPermissionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'permissions': {}})


class DashboardUserPermissionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'user_permissions': {}, 'dashboard_id': pk})


class DashboardRolePermissionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'role_permissions': {}, 'dashboard_id': pk})


# Dashboard Scheduling Views
class DashboardSchedulingView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'scheduling': {}})


class ScheduleDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'dashboard scheduled', 'dashboard_id': pk})


class UnscheduleDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'dashboard unscheduled', 'dashboard_id': pk})


# ViewSets for the router
class DashboardViewSet(viewsets.ModelViewSet):
    queryset = Dashboard.objects.all()
    serializer_class = DashboardSerializer
    permission_classes = [permissions.IsAuthenticated]


class WidgetViewSet(viewsets.ModelViewSet):
    queryset = Widget.objects.all()
    serializer_class = WidgetSerializer
    permission_classes = [permissions.IsAuthenticated]


class LayoutViewSet(viewsets.ModelViewSet):
    queryset = DashboardWidget.objects.all()
    serializer_class = DashboardWidgetSerializer
    permission_classes = [permissions.IsAuthenticated]


class KPIViewSet(viewsets.ModelViewSet):
    queryset = KPI.objects.all()
    serializer_class = KPISerializer
    permission_classes = [permissions.IsAuthenticated]

