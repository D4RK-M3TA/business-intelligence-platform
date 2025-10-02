from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView
from .models import (
    ReportTemplate, ReportSection, ReportParameter, ScheduledReport, 
    GeneratedReport, ReportDelivery, ReportAnalytics, ReportArchive, ReportExport
)
from .serializers import (
    ReportTemplateSerializer, ReportSectionSerializer, ReportParameterSerializer,
    ScheduledReportSerializer, GeneratedReportSerializer, ReportDeliverySerializer,
    ReportAnalyticsSerializer, ReportArchiveSerializer, ReportExportSerializer
)


# Report Template Views
class ReportTemplateListView(ListAPIView):
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportTemplateDetailView(RetrieveAPIView):
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


# Report Section Views
class ReportSectionListView(ListAPIView):
    serializer_class = ReportSectionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        template_id = self.kwargs.get('pk')
        if template_id:
            return ReportSection.objects.filter(template_id=template_id)
        return ReportSection.objects.all()


class ReportSectionDetailView(RetrieveAPIView):
    queryset = ReportSection.objects.all()
    serializer_class = ReportSectionSerializer
    permission_classes = [permissions.IsAuthenticated]


# Report Parameter Views
class ReportParameterListView(ListAPIView):
    queryset = ReportParameter.objects.all()
    serializer_class = ReportParameterSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportParameterDetailView(RetrieveAPIView):
    queryset = ReportParameter.objects.all()
    serializer_class = ReportParameterSerializer
    permission_classes = [permissions.IsAuthenticated]


# Scheduled Report Views
class ScheduledReportListView(ListAPIView):
    queryset = ScheduledReport.objects.all()
    serializer_class = ScheduledReportSerializer
    permission_classes = [permissions.IsAuthenticated]


class ScheduledReportDetailView(RetrieveAPIView):
    queryset = ScheduledReport.objects.all()
    serializer_class = ScheduledReportSerializer
    permission_classes = [permissions.IsAuthenticated]


class ScheduledReportEnableView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'scheduled report enabled'})


class ScheduledReportDisableView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, pk):
        return Response({'status': 'scheduled report disabled'})


# Generated Report Views
class GeneratedReportListView(ListAPIView):
    queryset = GeneratedReport.objects.all()
    serializer_class = GeneratedReportSerializer
    permission_classes = [permissions.IsAuthenticated]


class GeneratedReportDetailView(RetrieveAPIView):
    queryset = GeneratedReport.objects.all()
    serializer_class = GeneratedReportSerializer
    permission_classes = [permissions.IsAuthenticated]


class GeneratedReportDownloadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        return Response({'download_url': f'/download/{pk}/'})


# Report Delivery Views
class ReportDeliveryListView(ListAPIView):
    queryset = ReportDelivery.objects.all()
    serializer_class = ReportDeliverySerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportDeliveryDetailView(RetrieveAPIView):
    queryset = ReportDelivery.objects.all()
    serializer_class = ReportDeliverySerializer
    permission_classes = [permissions.IsAuthenticated]


# Report Analytics Views
class ReportAnalyticsListView(ListAPIView):
    queryset = ReportAnalytics.objects.all()
    serializer_class = ReportAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportAnalyticsDetailView(RetrieveAPIView):
    queryset = ReportAnalytics.objects.all()
    serializer_class = ReportAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


# Report Archive Views
class ReportArchiveListView(ListAPIView):
    queryset = ReportArchive.objects.all()
    serializer_class = ReportArchiveSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportArchiveDetailView(RetrieveAPIView):
    queryset = ReportArchive.objects.all()
    serializer_class = ReportArchiveSerializer
    permission_classes = [permissions.IsAuthenticated]


# Report Export Views
class ReportExportListView(ListAPIView):
    queryset = ReportExport.objects.all()
    serializer_class = ReportExportSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportExportDetailView(RetrieveAPIView):
    queryset = ReportExport.objects.all()
    serializer_class = ReportExportSerializer
    permission_classes = [permissions.IsAuthenticated]


# Report Generation Views
class ReportGenerationView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, template_id=None):
        return Response({'status': 'report generation started'})


# Report Preview Views
class ReportPreviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, template_id):
        return Response({'preview': {}})


# Report Management Views
class BulkGenerateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'bulk generation started'})


class CleanupOldReportsView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        return Response({'status': 'cleanup completed'})


# Report Statistics Views
class ReportSummaryView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'summary': {}})


class ReportByTypeView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'by_type': {}})


class ReportByFormatView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'by_format': {}})


class ReportGenerationTimesView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        return Response({'generation_times': {}})


# ViewSets for the router
class ReportTemplateViewSet(viewsets.ModelViewSet):
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]


class ScheduledReportViewSet(viewsets.ModelViewSet):
    queryset = ScheduledReport.objects.all()
    serializer_class = ScheduledReportSerializer
    permission_classes = [permissions.IsAuthenticated]


class GeneratedReportViewSet(viewsets.ModelViewSet):
    queryset = GeneratedReport.objects.all()
    serializer_class = GeneratedReportSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportDeliveryViewSet(viewsets.ModelViewSet):
    queryset = ReportDelivery.objects.all()
    serializer_class = ReportDeliverySerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportAnalyticsViewSet(viewsets.ModelViewSet):
    queryset = ReportAnalytics.objects.all()
    serializer_class = ReportAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportArchiveViewSet(viewsets.ModelViewSet):
    queryset = ReportArchive.objects.all()
    serializer_class = ReportArchiveSerializer
    permission_classes = [permissions.IsAuthenticated]


class ReportExportViewSet(viewsets.ModelViewSet):
    queryset = ReportExport.objects.all()
    serializer_class = ReportExportSerializer
    permission_classes = [permissions.IsAuthenticated]

