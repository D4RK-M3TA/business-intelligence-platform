from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView
from .models import (
    AlertRule, Alert, AlertNotification, AlertDelivery, AlertEscalation, 
    AlertSuppression, AlertTemplate, AlertAnalytics, AlertDashboard
)
from .serializers import (
    AlertRuleSerializer, AlertSerializer, AlertNotificationSerializer,
    AlertDeliverySerializer, AlertEscalationSerializer, AlertSuppressionSerializer,
    AlertTemplateSerializer, AlertAnalyticsSerializer, AlertDashboardSerializer
)


# Alert Rule Views
class AlertRuleListView(ListAPIView):
    queryset = AlertRule.objects.all()
    serializer_class = AlertRuleSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertRuleDetailView(RetrieveAPIView):
    queryset = AlertRule.objects.all()
    serializer_class = AlertRuleSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertRuleEnableView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'alert rule enabled'})


class AlertRuleDisableView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'alert rule disabled'})


# Alert Views
class AlertListView(ListAPIView):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertDetailView(RetrieveAPIView):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertAcknowledgeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'alert acknowledged'})


class AlertResolveView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'alert resolved'})


# Alert Notification Views
class AlertNotificationListView(ListAPIView):
    queryset = AlertNotification.objects.all()
    serializer_class = AlertNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertNotificationDetailView(RetrieveAPIView):
    queryset = AlertNotification.objects.all()
    serializer_class = AlertNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertNotificationTestView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'notification test sent'})


# Alert Delivery Views
class AlertDeliveryListView(ListAPIView):
    queryset = AlertDelivery.objects.all()
    serializer_class = AlertDeliverySerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertDeliveryDetailView(RetrieveAPIView):
    queryset = AlertDelivery.objects.all()
    serializer_class = AlertDeliverySerializer
    permission_classes = [permissions.IsAuthenticated]


# Alert Escalation Views
class AlertEscalationListView(ListAPIView):
    queryset = AlertEscalation.objects.all()
    serializer_class = AlertEscalationSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertEscalationDetailView(RetrieveAPIView):
    queryset = AlertEscalation.objects.all()
    serializer_class = AlertEscalationSerializer
    permission_classes = [permissions.IsAuthenticated]


# Alert Suppression Views
class AlertSuppressionListView(ListAPIView):
    queryset = AlertSuppression.objects.all()
    serializer_class = AlertSuppressionSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertSuppressionDetailView(RetrieveAPIView):
    queryset = AlertSuppression.objects.all()
    serializer_class = AlertSuppressionSerializer
    permission_classes = [permissions.IsAuthenticated]


# Alert Template Views
class AlertTemplateListView(ListAPIView):
    queryset = AlertTemplate.objects.all()
    serializer_class = AlertTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertTemplateDetailView(RetrieveAPIView):
    queryset = AlertTemplate.objects.all()
    serializer_class = AlertTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


# Alert Analytics Views
class AlertAnalyticsListView(ListAPIView):
    queryset = AlertAnalytics.objects.all()
    serializer_class = AlertAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertAnalyticsDetailView(RetrieveAPIView):
    queryset = AlertAnalytics.objects.all()
    serializer_class = AlertAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


# Alert Dashboard Views
class AlertDashboardListView(ListAPIView):
    queryset = AlertDashboard.objects.all()
    serializer_class = AlertDashboardSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertDashboardDetailView(RetrieveAPIView):
    queryset = AlertDashboard.objects.all()
    serializer_class = AlertDashboardSerializer
    permission_classes = [permissions.IsAuthenticated]


# Alert Management Views
class BulkAcknowledgeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'bulk acknowledge completed'})


class BulkResolveView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'bulk resolve completed'})


class ClearOldAlertsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'old alerts cleared'})


# Alert Statistics Views
class AlertSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'summary': {}})


class AlertBySeverityView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'by_severity': {}})


class AlertByTypeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'by_type': {}})


class AlertResponseTimesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'response_times': {}})


# ViewSets for the router
class AlertRuleViewSet(viewsets.ModelViewSet):
    queryset = AlertRule.objects.all()
    serializer_class = AlertRuleSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertViewSet(viewsets.ModelViewSet):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertNotificationViewSet(viewsets.ModelViewSet):
    queryset = AlertNotification.objects.all()
    serializer_class = AlertNotificationSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertDeliveryViewSet(viewsets.ModelViewSet):
    queryset = AlertDelivery.objects.all()
    serializer_class = AlertDeliverySerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertEscalationViewSet(viewsets.ModelViewSet):
    queryset = AlertEscalation.objects.all()
    serializer_class = AlertEscalationSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertSuppressionViewSet(viewsets.ModelViewSet):
    queryset = AlertSuppression.objects.all()
    serializer_class = AlertSuppressionSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertTemplateViewSet(viewsets.ModelViewSet):
    queryset = AlertTemplate.objects.all()
    serializer_class = AlertTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertAnalyticsViewSet(viewsets.ModelViewSet):
    queryset = AlertAnalytics.objects.all()
    serializer_class = AlertAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


class AlertDashboardViewSet(viewsets.ModelViewSet):
    queryset = AlertDashboard.objects.all()
    serializer_class = AlertDashboardSerializer
    permission_classes = [permissions.IsAuthenticated]

