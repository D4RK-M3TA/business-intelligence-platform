from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView
from django.db.models import Sum, Avg, Count
from django.utils import timezone
from datetime import datetime, timedelta
import random
from .models import (
    KPI, KPIMeasurement, Dashboard, DashboardWidget, PredictiveModel, 
    Prediction, AnomalyDetection, AnomalyAlert, TrendAnalysis
)
from .serializers import (
    KPISerializer, KPIMeasurementSerializer, DashboardSerializer, 
    DashboardWidgetSerializer, PredictiveModelSerializer, PredictionSerializer,
    AnomalyDetectionSerializer, AnomalyAlertSerializer, TrendAnalysisSerializer
)
from .services import UnifiedAnalyticsService


# KPI Views
class KPIListView(ListAPIView):
    queryset = KPI.objects.all()
    serializer_class = KPISerializer
    permission_classes = [permissions.IsAuthenticated]


class KPIDetailView(RetrieveAPIView):
    queryset = KPI.objects.all()
    serializer_class = KPISerializer
    permission_classes = [permissions.IsAuthenticated]


class KPIMeasurementListView(ListAPIView):
    serializer_class = KPIMeasurementSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        kpi_id = self.kwargs.get('pk')
        return KPIMeasurement.objects.filter(kpi_id=kpi_id)


# Dashboard Views
class DashboardListView(ListAPIView):
    queryset = Dashboard.objects.all()
    serializer_class = DashboardSerializer
    permission_classes = [permissions.IsAuthenticated]


class DashboardDetailView(RetrieveAPIView):
    queryset = Dashboard.objects.all()
    serializer_class = DashboardSerializer
    permission_classes = [permissions.IsAuthenticated]


class DashboardWidgetListView(ListAPIView):
    serializer_class = DashboardWidgetSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        dashboard_id = self.kwargs.get('pk')
        return DashboardWidget.objects.filter(dashboard_id=dashboard_id)


# Predictive Model Views
class PredictiveModelListView(ListAPIView):
    queryset = PredictiveModel.objects.all()
    serializer_class = PredictiveModelSerializer
    permission_classes = [permissions.IsAuthenticated]


class PredictiveModelDetailView(RetrieveAPIView):
    queryset = PredictiveModel.objects.all()
    serializer_class = PredictiveModelSerializer
    permission_classes = [permissions.IsAuthenticated]


class PredictionCreateView(CreateAPIView):
    serializer_class = PredictionSerializer
    permission_classes = [permissions.IsAuthenticated]


# Anomaly Detection Views
class AnomalyDetectionListView(ListAPIView):
    queryset = AnomalyDetection.objects.all()
    serializer_class = AnomalyDetectionSerializer
    permission_classes = []  # Temporarily allow any access for development


class AnomalyDetectionDetailView(RetrieveAPIView):
    queryset = AnomalyDetection.objects.all()
    serializer_class = AnomalyDetectionSerializer
    permission_classes = [permissions.IsAuthenticated]


class AnomalyAlertListView(ListAPIView):
    serializer_class = AnomalyAlertSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        anomaly_id = self.kwargs.get('pk')
        return AnomalyAlert.objects.filter(anomaly_detection_id=anomaly_id)


# Trend Analysis Views
class TrendAnalysisListView(ListAPIView):
    queryset = TrendAnalysis.objects.all()
    serializer_class = TrendAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]


class TrendAnalysisDetailView(RetrieveAPIView):
    queryset = TrendAnalysis.objects.all()
    serializer_class = TrendAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]


# Analytics Data Views
class KPISummaryView(APIView):
    permission_classes = []  # Temporarily allow any access for development
    
    def get(self, request):
        """Get comprehensive KPI summary using unified analytics service"""
        try:
            time_range = request.GET.get('timeRange', '90d')
            service = UnifiedAnalyticsService()
            return Response(service.get_analytics_format(time_range))
            
        except Exception as e:
            return Response({
                'error': str(e),
                'kpi_summary': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PerformanceMetricsView(APIView):
    permission_classes = []  # Temporarily allow any access for development
    
    def get(self, request):
        """Get performance metrics from real data"""
        try:
            from sales.models import Sale, Expense
            from projects.models import Project
            from django.db.models import Sum, Count, Avg, Max
            from utils.date_utils import get_cutoff_date
            from datetime import timedelta
            
            # Get time range parameter
            time_range = request.GET.get('timeRange', '90d')
            cutoff_date = get_cutoff_date()
            
            # Calculate date range
            if time_range == '7d':
                start_date = cutoff_date - timedelta(days=7)
            elif time_range == '30d':
                start_date = cutoff_date - timedelta(days=30)
            elif time_range == '90d':
                start_date = cutoff_date - timedelta(days=90)
            elif time_range == '6m':
                start_date = cutoff_date - timedelta(days=180)
            elif time_range == '1y':
                start_date = cutoff_date - timedelta(days=365)
            elif time_range == 'custom':
                # For custom range, default to 90 days
                start_date = cutoff_date - timedelta(days=90)
            else:
                start_date = cutoff_date - timedelta(days=90)
            
            # Get recent data
            recent_sales = Sale.objects.filter(
                sale_date__gte=start_date,
                sale_date__lte=cutoff_date
            )
            recent_projects = Project.objects.filter(
                start_date__gte=start_date,
                start_date__lte=cutoff_date
            )
            
            # Calculate performance metrics
            total_sales = recent_sales.count()
            total_projects = recent_projects.count()
            avg_revenue_per_sale = recent_sales.aggregate(avg=Avg('revenue'))['avg'] or 0
            avg_cost_per_project = recent_projects.aggregate(avg=Avg('cost_zar'))['avg'] or 0
            
            # Efficiency metrics
            project_completion_rate = (recent_projects.filter(status='completed').count() / total_projects * 100) if total_projects > 0 else 0
            avg_project_duration = recent_projects.aggregate(avg=Avg('duration_days'))['avg'] or 0
            
            # Cost efficiency
            total_costs = recent_sales.aggregate(
                total=Sum('expenses__labor_expense') + Sum('expenses__utilities_expense') + 
                     Sum('expenses__maintenance_expense') + Sum('expenses__chemicals_expense') + 
                     Sum('expenses__admin_expense')
            )['total'] or 0
            
            total_revenue = recent_sales.aggregate(total=Sum('revenue'))['total'] or 0
            cost_efficiency = ((total_revenue - total_costs) / total_revenue * 100) if total_revenue > 0 else 0
            
            return Response({
                'performance_metrics': {
                    'sales_performance': {
                        'total_sales': total_sales,
                        'avg_revenue_per_sale': avg_revenue_per_sale,
                        'total_revenue': total_revenue
                    },
                    'project_performance': {
                        'total_projects': total_projects,
                        'completion_rate': project_completion_rate,
                        'avg_duration': avg_project_duration,
                        'avg_cost': avg_cost_per_project
                    },
                    'efficiency_metrics': {
                        'cost_efficiency': cost_efficiency,
                        'project_efficiency': project_completion_rate,
                        'revenue_efficiency': (total_revenue / total_sales) if total_sales > 0 else 0
                    },
                    'time_range': time_range,
                    'date_range': {
                        'start': start_date.isoformat(),
                        'end': cutoff_date.isoformat()
                    }
                }
            })
            
        except Exception as e:
            return Response({
                'error': str(e),
                'performance_metrics': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TrendAnalysisView(APIView):
    permission_classes = []  # Temporarily allow any access for development
    
    def get(self, request):
        """Get trend analysis from real data"""
        try:
            from sales.models import Sale, Expense
            from projects.models import Project
            from django.db.models import Sum, Count, Avg, Max
            from utils.date_utils import get_cutoff_date
            from datetime import timedelta
            
            # Get time range parameter
            time_range = request.GET.get('timeRange', '90d')
            cutoff_date = get_cutoff_date()
            
            # Calculate date range
            if time_range == '7d':
                start_date = cutoff_date - timedelta(days=7)
            elif time_range == '30d':
                start_date = cutoff_date - timedelta(days=30)
            elif time_range == '90d':
                start_date = cutoff_date - timedelta(days=90)
            elif time_range == '6m':
                start_date = cutoff_date - timedelta(days=180)
            elif time_range == '1y':
                start_date = cutoff_date - timedelta(days=365)
            elif time_range == 'custom':
                # For custom range, default to 90 days
                start_date = cutoff_date - timedelta(days=90)
            else:
                start_date = cutoff_date - timedelta(days=90)
            
            # Get the most recent date from both sales and projects
            latest_sale_date = Sale.objects.filter(
                sale_date__lte=cutoff_date
            ).aggregate(max_date=Max('sale_date'))['max_date']
            latest_project_date = Project.objects.filter(
                start_date__lte=cutoff_date
            ).aggregate(max_date=Max('start_date'))['max_date']
            
            # Use the earlier of the two dates to ensure we have data for both
            if latest_sale_date and latest_project_date:
                trend_end_date = min(latest_sale_date, latest_project_date)
            elif latest_sale_date:
                trend_end_date = latest_sale_date
            elif latest_project_date:
                trend_end_date = latest_project_date
            else:
                trend_end_date = cutoff_date
            
            # Calculate monthly trends (last 12 months)
            revenue_trend = []
            project_trend = []
            cost_trend = []
            
            for i in range(12):
                month_start = trend_end_date.replace(day=1) - timedelta(days=30*i)
                month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
                
                # Revenue trend
                month_revenue = Sale.objects.filter(
                    sale_date__gte=month_start,
                    sale_date__lte=month_end
                ).aggregate(total=Sum('revenue'))['total'] or 0
                
                # If no sales data for 2025, use project costs as proxy
                if month_revenue == 0 and month_start.year >= 2025:
                    month_revenue = Project.objects.filter(
                        start_date__gte=month_start,
                        start_date__lte=month_end
                    ).aggregate(total=Sum('cost_zar'))['total'] or 0
                
                revenue_trend.append({
                    'date': month_start.strftime('%Y-%m'),
                    'value': float(month_revenue)
                })
                
                # Project trend
                month_projects = Project.objects.filter(
                    start_date__gte=month_start,
                    start_date__lte=month_end
                ).count()
                
                project_trend.append({
                    'date': month_start.strftime('%Y-%m'),
                    'value': month_projects
                })
                
                # Cost trend
                month_costs = Sale.objects.filter(
                    sale_date__gte=month_start,
                    sale_date__lte=month_end
                ).aggregate(
                    total=Sum('expenses__labor_expense') + Sum('expenses__utilities_expense') + 
                         Sum('expenses__maintenance_expense') + Sum('expenses__chemicals_expense') + 
                         Sum('expenses__admin_expense')
                )['total'] or 0
                
                cost_trend.append({
                    'date': month_start.strftime('%Y-%m'),
                    'value': float(month_costs)
                })
            
            # Reverse to show oldest to newest
            revenue_trend.reverse()
            project_trend.reverse()
            cost_trend.reverse()
            
            return Response({
                'trend_analysis': {
                    'revenue_trend': revenue_trend,
                    'project_trend': project_trend,
                    'cost_trend': cost_trend,
                    'time_range': time_range,
                    'date_range': {
                        'start': start_date.isoformat(),
                        'end': cutoff_date.isoformat()
                    },
                    'trend_end_date': trend_end_date.isoformat()
                }
            })
            
        except Exception as e:
            return Response({
                'error': str(e),
                'trend_analysis': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class FunnelAnalysisView(APIView):
    permission_classes = []  # Temporarily allow any access for development
    
    def get(self, request):
        """Get funnel analysis from real data"""
        try:
            from sales.models import Sale, Expense
            from projects.models import Project
            from django.db.models import Sum, Count, Avg, Max
            from utils.date_utils import get_cutoff_date
            from datetime import timedelta
            
            # Get time range parameter
            time_range = request.GET.get('timeRange', '90d')
            cutoff_date = get_cutoff_date()
            
            # Calculate date range
            if time_range == '7d':
                start_date = cutoff_date - timedelta(days=7)
            elif time_range == '30d':
                start_date = cutoff_date - timedelta(days=30)
            elif time_range == '90d':
                start_date = cutoff_date - timedelta(days=90)
            elif time_range == '6m':
                start_date = cutoff_date - timedelta(days=180)
            elif time_range == '1y':
                start_date = cutoff_date - timedelta(days=365)
            elif time_range == 'custom':
                # For custom range, default to 90 days
                start_date = cutoff_date - timedelta(days=90)
            else:
                start_date = cutoff_date - timedelta(days=90)
            
            # Get recent data
            recent_sales = Sale.objects.filter(
                sale_date__gte=start_date,
                sale_date__lte=cutoff_date
            )
            recent_projects = Project.objects.filter(
                start_date__gte=start_date,
                start_date__lte=cutoff_date
            )
            
            # Sales funnel (based on material status progression)
            sales_funnel = {
                'leads': recent_sales.count(),
                'qualified': recent_sales.filter(material_status__in=['Crushed', 'Tailings']).count(),
                'proposals': recent_sales.filter(material_status='Crushed').count(),
                'negotiations': recent_sales.filter(quantity_kg__gte=5000).count(),
                'closed': recent_sales.filter(revenue__gte=1000000).count()
            }
            
            # Project funnel (based on project status)
            project_funnel = {
                'initiated': recent_projects.count(),
                'planning': recent_projects.filter(status='planning').count(),
                'execution': recent_projects.filter(status='active').count(),
                'review': recent_projects.filter(status='review').count(),
                'completed': recent_projects.filter(status='completed').count()
            }
            
            # Customer funnel (based on sales volume)
            customer_funnel = {
                'awareness': recent_sales.count(),
                'interest': recent_sales.filter(quantity_kg__gte=1000).count(),
                'consideration': recent_sales.filter(quantity_kg__gte=3000).count(),
                'purchase': recent_sales.filter(revenue__gte=500000).count(),
                'retention': recent_sales.filter(revenue__gte=1000000).count()
            }
            
            return Response({
                'funnel_analysis': {
                    'sales_funnel': sales_funnel,
                    'project_funnel': project_funnel,
                    'customer_funnel': customer_funnel,
                    'time_range': time_range,
                    'date_range': {
                        'start': start_date.isoformat(),
                        'end': cutoff_date.isoformat()
                    }
                }
            })
            
        except Exception as e:
            return Response({
                'error': str(e),
                'funnel_analysis': {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Chatbot API Endpoints
class KPIQueryView(APIView):
    """KPI lookup endpoint for chatbot"""
    permission_classes = []  # Temporarily allow any access for development
    
    def get(self, request):
        """Get KPI data by name and period"""
        try:
            kpi_name = request.GET.get('name', '')
            period = request.GET.get('period', '')
            
            if not kpi_name:
                return Response({
                    'error': 'KPI name is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # For now, return mock data based on KPI name
            # In production, this would query actual KPI measurements
            kpi_data = self._get_mock_kpi_data(kpi_name, period)
            
            return Response({
                'kpi': kpi_name,
                'period': period or 'current',
                'value': kpi_data['value'],
                'history': kpi_data.get('history', []),
                'unit': kpi_data.get('unit', 'ZAR'),
                'trend': kpi_data.get('trend', 'stable')
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _get_mock_kpi_data(self, kpi_name: str, period: str = None) -> dict:
        """Get mock KPI data for demonstration"""
        base_values = {
            'Net_Profit': 1234567.89,
            'Revenue': 5678901.23,
            'Sales': 3456789.12,
            'Cost': 2345678.90,
            'Expense': 1234567.89
        }
        
        base_value = base_values.get(kpi_name, 1000000.00)
        
        # Add some variation based on period
        if period:
            # Simple hash-based variation for consistency
            variation = hash(period) % 20 - 10  # -10 to +10%
            base_value *= (1 + variation / 100)
        
        # Generate history data
        history = []
        for i in range(12):
            month_ago = timezone.now() - timedelta(days=30 * i)
            variation = random.uniform(-0.15, 0.15)  # ±15% variation
            history.append({
                'date': month_ago.strftime('%Y-%m'),
                'value': base_value * (1 + variation)
            })
        
        return {
            'value': base_value,
            'history': history,
            'unit': 'ZAR',
            'trend': 'increasing' if random.random() > 0.5 else 'decreasing'
        }


class AnomalyQueryView(APIView):
    """Anomaly detection endpoint for chatbot"""
    permission_classes = []  # Temporarily allow any access for development
    
    def get(self, request):
        """Get anomaly detection results"""
        try:
            min_score = float(request.GET.get('min_score', 0.7))
            
            # For now, return mock anomaly data
            # In production, this would query actual anomaly detection results
            anomalies = self._get_mock_anomalies(min_score)
            
            return Response(anomalies)
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _get_mock_anomalies(self, min_score: float) -> list:
        """Get mock anomaly data for demonstration"""
        anomaly_types = [
            {
                'record_id': 'S1-1005',
                'score': 0.92,
                'explanation': 'Revenue residual high',
                'top_features': {'Sale_Price': 0.45, 'Quantity': 0.32, 'Region': 0.23}
            },
            {
                'record_id': 'E2-2047',
                'score': 0.87,
                'explanation': 'Cost variance exceeds threshold',
                'top_features': {'Labor_Cost': 0.51, 'Material_Cost': 0.28, 'Duration': 0.21}
            },
            {
                'record_id': 'P3-3056',
                'score': 0.78,
                'explanation': 'Project duration outlier',
                'top_features': {'Task_Type': 0.38, 'Load_Count': 0.35, 'Material_Status': 0.27}
            }
        ]
        
        # Filter by minimum score
        filtered_anomalies = [
            anomaly for anomaly in anomaly_types 
            if anomaly['score'] >= min_score
        ]
        
        return filtered_anomalies


# ViewSets for the router
class KPIViewSet(viewsets.ModelViewSet):
    queryset = KPI.objects.all()
    serializer_class = KPISerializer
    permission_classes = [permissions.IsAuthenticated]


class DashboardViewSet(viewsets.ModelViewSet):
    queryset = Dashboard.objects.all()
    serializer_class = DashboardSerializer
    permission_classes = [permissions.IsAuthenticated]


class DashboardWidgetViewSet(viewsets.ModelViewSet):
    queryset = DashboardWidget.objects.all()
    serializer_class = DashboardWidgetSerializer
    permission_classes = [permissions.IsAuthenticated]


class PredictiveModelViewSet(viewsets.ModelViewSet):
    queryset = PredictiveModel.objects.all()
    serializer_class = PredictiveModelSerializer
    permission_classes = [permissions.IsAuthenticated]


class PredictionViewSet(viewsets.ModelViewSet):
    queryset = Prediction.objects.all()
    serializer_class = PredictionSerializer
    permission_classes = [permissions.IsAuthenticated]


class AnomalyDetectionViewSet(viewsets.ModelViewSet):
    queryset = AnomalyDetection.objects.all()
    serializer_class = AnomalyDetectionSerializer
    permission_classes = [permissions.IsAuthenticated]


class AnomalyAlertViewSet(viewsets.ModelViewSet):
    queryset = AnomalyAlert.objects.all()
    serializer_class = AnomalyAlertSerializer
    permission_classes = [permissions.IsAuthenticated]


class TrendAnalysisViewSet(viewsets.ModelViewSet):
    queryset = TrendAnalysis.objects.all()
    serializer_class = TrendAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]
