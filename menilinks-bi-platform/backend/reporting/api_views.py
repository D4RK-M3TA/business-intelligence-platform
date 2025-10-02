"""
API views for report generation and management
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib.auth.models import User

from .models import GeneratedReport, ReportTemplate, ScheduledReport
from .services import MLReportGenerator


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_reports(request):
    """Get all generated reports"""
    try:
        reports = GeneratedReport.objects.all().order_by('-generation_date')
        
        report_list = []
        for report in reports:
            report_list.append({
                'id': str(report.id),
                'name': report.name,
                'type': 'ML Analytics',
                'format': 'PDF/CSV',
                'status': report.status,
                'size': f"{report.file_size / 1024 / 1024:.1f} MB" if report.file_size else "0 MB",
                'downloads': 0,  # TODO: Implement download tracking
                'createdAt': timezone.localtime(report.generation_date).isoformat(),
                'created_at': timezone.localtime(report.generation_date).isoformat(),  # Keep both for compatibility
                'created_by': report.created_by.username if report.created_by else 'System',
                'last_run': timezone.localtime(report.generation_date).isoformat(),
                'data_points': report.parameters.get('data_summary', {}).get('total_sales', 0) or 
                              report.parameters.get('data_summary', {}).get('total_projects', 0) or 0,
                'model_type': report.parameters.get('forecast', {}).get('model_type', 'ML Model') or
                             report.parameters.get('predictions', {}).get('model_type', 'ML Model') or 'ML Model'
            })
        
        return Response({
            'success': True,
            'data': {
                'reports': report_list,
                'summary': {
                    'totalReports': len(report_list),
                    'total_reports': len(report_list),  # Keep both for compatibility
                    'completed': len([r for r in report_list if r['status'] == 'completed']),
                    'generating': len([r for r in report_list if r['status'] == 'generating']),
                    'failed': len([r for r in report_list if r['status'] == 'failed']),
                    'scheduled': 0,  # No scheduled reports currently
                    'downloads': sum(r['downloads'] for r in report_list),
                    'total_downloads': sum(r['downloads'] for r in report_list)  # Keep both for compatibility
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
def generate_report(request):
    """Generate a new ML report"""
    try:
        report_type = request.data.get('type')
        user = request.user
        
        generator = MLReportGenerator()
        
        if report_type == 'sales_forecast':
            report = generator.generate_sales_forecast_report(user)
        elif report_type == 'project_cost':
            report = generator.generate_project_cost_report(user)
        elif report_type == 'chrome_price':
            report = generator.generate_chrome_price_report(user)
        elif report_type == 'customer_segmentation':
            report = generator.generate_customer_segmentation_report(user)
        elif report_type == 'churn_analysis':
            report = generator.generate_churn_analysis_report(user)
        else:
            return Response({
                'success': False,
                'error': f'Unknown report type: {report_type}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'data': {
                'report_id': str(report.id),
                'name': report.name,
                'status': report.status,
                'message': 'Report generated successfully' if report.status == 'completed' else 'Report generation failed'
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_report_details(request, report_id):
    """Get detailed information about a specific report"""
    try:
        report = GeneratedReport.objects.get(id=report_id)
        
        return Response({
            'success': True,
            'data': {
                'id': str(report.id),
                'name': report.name,
                'status': report.status,
                'generated_at': report.generation_date.isoformat(),
                'created_by': report.created_by.username if report.created_by else 'System',
                'file_size': report.file_size,
                'processing_time': float(report.processing_time) if report.processing_time else 0,
                'parameters': report.parameters,
                'error_message': report.error_message if report.status == 'failed' else None
            }
        })
        
    except GeneratedReport.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Report not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_report(request, report_id, format_type='json'):
    """Download a report in specified format"""
    import os
    import json
    import csv
    from django.http import HttpResponse, FileResponse
    from django.conf import settings
    
    try:
        report = GeneratedReport.objects.get(id=report_id)
        
        if report.status != 'completed':
            return Response({
                'success': False,
                'error': 'Report not ready for download'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Generate filename
        safe_name = report.name.replace(' ', '_').replace('/', '_')
        filename = f"{safe_name}_{report.id}.{format_type}"
        
        if format_type == 'json':
            # Return JSON data directly
            response = HttpResponse(
                json.dumps(report.parameters, indent=2, default=str),
                content_type='application/json'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
            
        elif format_type == 'csv':
            # Convert report data to CSV
            import io
            
            # Create CSV content
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow(['Report Name', 'Generated At', 'Status', 'Data Summary'])
            
            # Write main data
            data_summary = report.parameters.get('data_summary', {})
            writer.writerow([
                report.name,
                timezone.localtime(report.generation_date).isoformat(),
                report.status,
                json.dumps(data_summary, default=str)
            ])
            
            # Add insights if available
            insights = report.parameters.get('insights', [])
            if insights:
                writer.writerow([])  # Empty row
                writer.writerow(['Insights'])
                for insight in insights:
                    writer.writerow([insight])
            
            # Add predictions if available
            predictions = report.parameters.get('predictions', {})
            if predictions:
                writer.writerow([])  # Empty row
                writer.writerow(['Predictions'])
                for key, value in predictions.items():
                    if isinstance(value, (list, dict)):
                        writer.writerow([key, json.dumps(value, default=str)])
                    else:
                        writer.writerow([key, str(value)])
            
            response = HttpResponse(
                output.getvalue(),
                content_type='text/csv'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
            
        elif format_type == 'pdf':
            # Generate actual PDF using ReportLab
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            import io
            
            # Create PDF in memory
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            story.append(Paragraph(report.name, title_style))
            story.append(Spacer(1, 12))
            
            # Report metadata
            meta_data = [
                ['Generated At:', timezone.localtime(report.generation_date).strftime('%Y-%m-%d %H:%M:%S')],
                ['Status:', report.status.title()],
                ['Created By:', report.created_by.username if report.created_by else 'System'],
                ['File Size:', f"{report.file_size / 1024 / 1024:.1f} MB" if report.file_size else "0 MB"]
            ]
            
            meta_table = Table(meta_data, colWidths=[2*inch, 3*inch])
            meta_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(meta_table)
            story.append(Spacer(1, 20))
            
            # Data Summary
            data_summary = report.parameters.get('data_summary', {})
            if data_summary:
                story.append(Paragraph('Data Summary', styles['Heading2']))
                story.append(Spacer(1, 12))
                
                summary_data = [['Metric', 'Value']]
                for key, value in data_summary.items():
                    if isinstance(value, (int, float)):
                        if 'cost' in key.lower() or 'revenue' in key.lower():
                            summary_data.append([key.replace('_', ' ').title(), f"R {value:,.2f}"])
                        else:
                            summary_data.append([key.replace('_', ' ').title(), f"{value:,}"])
                    else:
                        summary_data.append([key.replace('_', ' ').title(), str(value)])
                
                summary_table = Table(summary_data, colWidths=[2.5*inch, 2.5*inch])
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(summary_table)
                story.append(Spacer(1, 20))
            
            # Insights
            insights = report.parameters.get('insights', [])
            if insights:
                story.append(Paragraph('Key Insights', styles['Heading2']))
                story.append(Spacer(1, 12))
                
                for insight in insights:
                    story.append(Paragraph(f"• {insight}", styles['Normal']))
                    story.append(Spacer(1, 6))
                story.append(Spacer(1, 20))
            
            # Predictions
            predictions = report.parameters.get('predictions', {})
            if predictions:
                story.append(Paragraph('Predictions', styles['Heading2']))
                story.append(Spacer(1, 12))
                
                for key, value in predictions.items():
                    if isinstance(value, (list, dict)):
                        story.append(Paragraph(f"<b>{key.replace('_', ' ').title()}:</b>", styles['Normal']))
                        story.append(Paragraph(f"{json.dumps(value, indent=2, default=str)}", styles['Normal']))
                        story.append(Spacer(1, 12))
                    else:
                        story.append(Paragraph(f"<b>{key.replace('_', ' ').title()}:</b> {value}", styles['Normal']))
                        story.append(Spacer(1, 6))
            
            # Build PDF
            doc.build(story)
            buffer.seek(0)
            
            response = HttpResponse(
                buffer.getvalue(),
                content_type='application/pdf'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
            
        else:
            return Response({
                'success': False,
                'error': f'Unsupported format: {format_type}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
    except GeneratedReport.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Report not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_report(request, report_id):
    """Delete a report"""
    try:
        report = GeneratedReport.objects.get(id=report_id)
        report.delete()
        
        return Response({
            'success': True,
            'message': 'Report deleted successfully'
        })
        
    except GeneratedReport.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Report not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_report_templates(request):
    """Get available report templates"""
    try:
        templates = ReportTemplate.objects.filter(is_active=True)
        
        template_list = []
        for template in templates:
            template_list.append({
                'id': str(template.id),
                'name': template.name,
                'description': template.description,
                'type': template.get_report_type_display(),
                'format': template.get_format_type_display(),
                'is_default': template.is_default
            })
        
        return Response({
            'success': True,
            'data': {
                'templates': template_list
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_scheduled_reports(request):
    """Get scheduled reports"""
    try:
        scheduled_reports = ScheduledReport.objects.all().order_by('-created_at')
        
        report_list = []
        for report in scheduled_reports:
            report_list.append({
                'id': str(report.id),
                'name': report.name,
                'description': report.description,
                'frequency': report.get_frequency_display(),
                'status': report.get_status_display(),
                'next_run': report.next_run.isoformat() if report.next_run else None,
                'last_run': report.last_run.isoformat() if report.last_run else None,
                'recipients': report.recipients
            })
        
        return Response({
            'success': True,
            'data': {
                'scheduled_reports': report_list
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def schedule_report(request):
    """Schedule a new report"""
    try:
        # This would create a scheduled report
        # For now, just return success
        return Response({
            'success': True,
            'message': 'Report scheduled successfully'
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_report_analytics(request):
    """Get report analytics and usage statistics"""
    try:
        # Calculate analytics
        total_reports = GeneratedReport.objects.count()
        completed_reports = GeneratedReport.objects.filter(status='completed').count()
        failed_reports = GeneratedReport.objects.filter(status='failed').count()
        
        # Get recent reports
        recent_reports = GeneratedReport.objects.filter(
            generation_date__gte=timezone.now() - timedelta(days=30)
        )
        
        # Calculate success rate
        success_rate = (completed_reports / total_reports * 100) if total_reports > 0 else 0
        
        # Get reports by type
        reports_by_type = {}
        for report in recent_reports:
            report_type = 'ML Analytics'  # All our reports are ML Analytics
            reports_by_type[report_type] = reports_by_type.get(report_type, 0) + 1
        
        return Response({
            'success': True,
            'data': {
                'total_reports': total_reports,
                'completed_reports': completed_reports,
                'failed_reports': failed_reports,
                'success_rate': round(success_rate, 2),
                'reports_by_type': reports_by_type,
                'recent_activity': [
                    {
                        'date': report.generation_date.isoformat(),
                        'name': report.name,
                        'status': report.status
                    }
                    for report in recent_reports[:10]
                ]
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
