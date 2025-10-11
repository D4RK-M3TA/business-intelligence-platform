"""
API views for alerts that integrate with real platform data
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from .models import Alert, AlertRule
from .services import AlertGenerationService, AlertSummaryService
from .serializers import AlertSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def alert_summary(request):
    """Get alert summary statistics"""
    try:
        service = AlertSummaryService()
        summary = service.get_alert_summary()
        
        return Response({
            'success': True,
            'data': {
                'summary': summary,
                'timestamp': timezone.now().isoformat()
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def active_alerts(request):
    """Get active alerts with filtering and pagination"""
    try:
        # Get query parameters
        severity = request.GET.get('severity', 'all')
        category = request.GET.get('category', 'all')
        search = request.GET.get('search', '')
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        
        # Build queryset
        queryset = Alert.objects.filter(status='active').order_by('-triggered_at')
        
        # Apply filters
        if severity != 'all':
            queryset = queryset.filter(severity=severity)
        
        if category != 'all':
            queryset = queryset.filter(context_data__category=category)
        
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | 
                Q(message__icontains=search)
            )
        
        # Pagination
        start = (page - 1) * page_size
        end = start + page_size
        alerts = queryset[start:end]
        
        # Serialize data
        serializer = AlertSerializer(alerts, many=True)
        
        return Response({
            'success': True,
            'data': {
                'alerts': serializer.data,
                'pagination': {
                    'currentPage': page,
                    'pageSize': page_size,
                    'totalItems': queryset.count(),
                    'totalPages': (queryset.count() + page_size - 1) // page_size,
                    'has_next': end < queryset.count(),
                    'has_previous': page > 1
                }
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def alert_history(request):
    """Get alert history (resolved and acknowledged alerts)"""
    try:
        # Get query parameters
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        
        # Build queryset for resolved/acknowledged alerts
        queryset = Alert.objects.filter(
            status__in=['resolved', 'acknowledged']
        ).order_by('-triggered_at')
        
        # Pagination
        start = (page - 1) * page_size
        end = start + page_size
        alerts = queryset[start:end]
        
        # Serialize data
        serializer = AlertSerializer(alerts, many=True)
        
        return Response({
            'success': True,
            'data': {
                'alerts': serializer.data,
                'pagination': {
                    'currentPage': page,
                    'pageSize': page_size,
                    'totalItems': queryset.count(),
                    'totalPages': (queryset.count() + page_size - 1) // page_size,
                    'has_next': end < queryset.count(),
                    'has_previous': page > 1
                }
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def acknowledge_alert(request, alert_id):
    """Acknowledge an alert"""
    try:
        alert = Alert.objects.get(id=alert_id, status='active')
        alert.status = 'acknowledged'
        alert.acknowledged_by = request.user
        alert.acknowledged_at = timezone.now()
        alert.save()
        
        return Response({
            'success': True,
            'message': 'Alert acknowledged successfully'
        })
    except Alert.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Alert not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resolve_alert(request, alert_id):
    """Resolve an alert"""
    try:
        alert = Alert.objects.get(id=alert_id, status__in=['active', 'acknowledged'])
        alert.status = 'resolved'
        alert.resolved_by = request.user
        alert.resolved_at = timezone.now()
        alert.save()
        
        return Response({
            'success': True,
            'message': 'Alert resolved successfully'
        })
    except Alert.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Alert not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_acknowledge(request):
    """Bulk acknowledge multiple alerts"""
    try:
        alert_ids = request.data.get('alert_ids', [])
        if not alert_ids:
            return Response({
                'success': False,
                'error': 'No alert IDs provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        updated_count = Alert.objects.filter(
            id__in=alert_ids,
            status='active'
        ).update(
            status='acknowledged',
            acknowledged_by=request.user,
            acknowledged_at=timezone.now()
        )
        
        return Response({
            'success': True,
            'message': f'{updated_count} alerts acknowledged successfully'
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_alerts(request):
    """Manually trigger alert generation"""
    try:
        service = AlertGenerationService()
        alerts_data = service.generate_business_alerts()
        created_alerts = service.create_alert_instances(alerts_data)
        
        return Response({
            'success': True,
            'message': f'{len(created_alerts)} new alerts generated',
            'data': {
                'generated_count': len(created_alerts),
                'alerts': AlertSerializer(created_alerts, many=True).data
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def alert_categories(request):
    """Get available alert categories"""
    try:
        categories = Alert.objects.filter(status='active').values_list(
            'context_data__category', flat=True
        ).distinct()
        
        # Filter out None values and add default categories
        category_list = [cat for cat in categories if cat is not None]
        if not category_list:
            category_list = ['Business', 'System', 'Customer', 'Projects']
        
        return Response({
            'success': True,
            'data': {
                'categories': category_list
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def alert_severities(request):
    """Get available alert severities"""
    try:
        severities = Alert.objects.filter(status='active').values_list(
            'severity', flat=True
        ).distinct()
        
        # Add default severities if none exist
        severity_list = list(severities) if severities else ['critical', 'high', 'warning', 'medium', 'info']
        
        return Response({
            'success': True,
            'data': {
                'severities': severity_list
            }
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

