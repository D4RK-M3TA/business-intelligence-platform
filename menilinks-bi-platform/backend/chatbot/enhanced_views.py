"""
Enhanced API Views for Natural Language Query (NLQ) & Auto-Report Generator
"""
import json
import logging
from datetime import datetime
from typing import Dict, Any
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.http import JsonResponse, HttpResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from .services import BIChatbotService
from .nlq_parser import NLQParser
from .query_builder import QueryBuilder
from .visualization_engine import VisualizationEngine, ChartConfig, TableConfig, ReportConfig

logger = logging.getLogger(__name__)


@method_decorator(csrf_exempt, name='dispatch')
class EnhancedChatView(APIView):
    """Enhanced chat endpoint with NLQ capabilities"""
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access for testing
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.chatbot_service = BIChatbotService()
    
    def post(self, request):
        """Enhanced chat endpoint with NLQ, visualization, and reporting capabilities"""
        try:
            # Extract request data
            data = request.data
            user_id = str(request.user.id) if request.user.is_authenticated else 'anonymous'
            session_id = data.get('session_id', f'session_{user_id}_{int(datetime.now().timestamp())}')
            message = data.get('message', '').strip()
            
            if not message:
                return Response({
                    'error': 'Message is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get user role for RBAC
            user_role = getattr(request.user, 'role', 'User') if request.user.is_authenticated else 'Guest'
            
            # Get client information for audit
            ip_address = self._get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            
            # Process query through enhanced chatbot service
            response_data = self.chatbot_service.process_query(
                user_id=user_id,
                session_id=session_id,
                message=message,
                user_role=user_role,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            # Return enhanced response
            return Response({
                'reply': response_data['reply'],
                'sources': response_data.get('sources', []),
                'actions': response_data.get('actions', []),
                'model_version': response_data.get('model_version', '2.0'),
                'confidence': response_data.get('confidence', 0.0),
                'intent': response_data.get('intent', 'general'),
                'processing_time': response_data.get('processing_time', 0.0),
                # Enhanced fields
                'query_type': response_data.get('query_type', 'general'),
                'visualizations': response_data.get('visualizations', []),
                'tables': response_data.get('tables', []),
                'reports': response_data.get('reports', []),
                'data_available': response_data.get('data_available', True)
            })
            
        except Exception as e:
            logger.error(f"Error in enhanced chat endpoint: {e}")
            return Response({
                'error': 'Internal server error',
                'reply': 'I encountered an error processing your request. Please try again.',
                'sources': [],
                'actions': [],
                'model_version': '2.0',
                'confidence': 0.0,
                'data_available': False
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


@method_decorator(csrf_exempt, name='dispatch')
class NLQParserView(APIView):
    """API endpoint for testing NLQ parsing"""
    permission_classes = [permissions.AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.nlq_parser = NLQParser()
    
    def post(self, request):
        """Parse natural language query"""
        try:
            data = request.data
            query = data.get('query', '').strip()
            
            if not query:
                return Response({
                    'error': 'Query is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Parse the query
            parsed_query = self.nlq_parser.parse(query)
            
            return Response({
                'success': True,
                'query': query,
                'parsed_query': {
                    'query_type': parsed_query.query_type.value,
                    'metrics': [
                        {
                            'name': metric.name,
                            'aggregation': metric.aggregation,
                            'alias': metric.alias
                        } for metric in parsed_query.metrics
                    ],
                    'time_range': {
                        'start_date': parsed_query.time_range.start_date.isoformat() if parsed_query.time_range and parsed_query.time_range.start_date else None,
                        'end_date': parsed_query.time_range.end_date.isoformat() if parsed_query.time_range and parsed_query.time_range.end_date else None,
                        'relative_period': parsed_query.time_range.relative_period if parsed_query.time_range else None
                    } if parsed_query.time_range else None,
                    'filters': [
                        {
                            'field': filter_spec.field,
                            'operator': filter_spec.operator,
                            'value': filter_spec.value
                        } for filter_spec in parsed_query.filters
                    ],
                    'group_by': [
                        {
                            'field': group_spec.field,
                            'alias': group_spec.alias
                        } for group_spec in parsed_query.group_by
                    ],
                    'comparison_metrics': [
                        {
                            'name': metric.name,
                            'aggregation': metric.aggregation,
                            'alias': metric.alias
                        } for metric in parsed_query.comparison_metrics
                    ] if parsed_query.comparison_metrics else None,
                    'confidence': parsed_query.confidence
                }
            })
            
        except Exception as e:
            logger.error(f"Error parsing NLQ: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@method_decorator(csrf_exempt, name='dispatch')
class QueryBuilderView(APIView):
    """API endpoint for testing query building"""
    permission_classes = [permissions.AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.query_builder = QueryBuilder()
        self.nlq_parser = NLQParser()
    
    def post(self, request):
        """Build query from natural language"""
        try:
            data = request.data
            query = data.get('query', '').strip()
            
            if not query:
                return Response({
                    'error': 'Query is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Parse and build query
            parsed_query = self.nlq_parser.parse(query)
            query_result = self.query_builder.build_query(parsed_query)
            
            return Response({
                'success': True,
                'query': query,
                'parsed_query': {
                    'query_type': parsed_query.query_type.value,
                    'confidence': parsed_query.confidence
                },
                'query_result': query_result
            })
            
        except Exception as e:
            logger.error(f"Error building query: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@method_decorator(csrf_exempt, name='dispatch')
class VisualizationView(APIView):
    """API endpoint for generating visualizations"""
    permission_classes = [permissions.AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.visualization_engine = VisualizationEngine()
    
    def post(self, request):
        """Generate visualization"""
        try:
            data = request.data
            visualization_type = data.get('type', 'chart')  # chart, table, report
            
            if visualization_type == 'chart':
                return self._generate_chart(data)
            elif visualization_type == 'table':
                return self._generate_table(data)
            elif visualization_type == 'report':
                return self._generate_report(data)
            else:
                return Response({
                    'error': f'Unsupported visualization type: {visualization_type}'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Error generating visualization: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _generate_chart(self, data: Dict[str, Any]) -> Response:
        """Generate chart visualization"""
        try:
            chart_config = ChartConfig(
                chart_type=data.get('chart_type', 'line'),
                title=data.get('title', 'Chart'),
                x_axis=data.get('x_axis', 'x'),
                y_axis=data.get('y_axis', 'y'),
                data=data.get('data', []),
                colors=data.get('colors'),
                width=data.get('width', 800),
                height=data.get('height', 400),
                show_legend=data.get('show_legend', True),
                show_grid=data.get('show_grid', True)
            )
            
            result = self.visualization_engine.generate_chart(chart_config)
            return Response(result)
            
        except Exception as e:
            logger.error(f"Error generating chart: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _generate_table(self, data: Dict[str, Any]) -> Response:
        """Generate table visualization"""
        try:
            table_config = TableConfig(
                title=data.get('title', 'Table'),
                headers=data.get('headers', []),
                data=data.get('data', []),
                format_numbers=data.get('format_numbers', True),
                sortable=data.get('sortable', True),
                paginated=data.get('paginated', False),
                page_size=data.get('page_size', 50)
            )
            
            result = self.visualization_engine.generate_table(table_config)
            return Response(result)
            
        except Exception as e:
            logger.error(f"Error generating table: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _generate_report(self, data: Dict[str, Any]) -> Response:
        """Generate report"""
        try:
            report_config = ReportConfig(
                title=data.get('title', 'Report'),
                sections=data.get('sections', []),
                format=data.get('format', 'pdf'),
                include_charts=data.get('include_charts', True),
                include_tables=data.get('include_tables', True),
                include_summary=data.get('include_summary', True)
            )
            
            result = self.visualization_engine.generate_report(report_config)
            return Response(result)
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@method_decorator(csrf_exempt, name='dispatch')
class ReportDownloadView(APIView):
    """API endpoint for downloading generated reports"""
    permission_classes = [permissions.AllowAny]
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.visualization_engine = VisualizationEngine()
    
    def post(self, request):
        """Download report in specified format"""
        try:
            data = request.data
            report_data = data.get('report_data', {})
            format_type = data.get('format', 'pdf')
            
            if not report_data:
                return Response({
                    'error': 'Report data is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Generate report
            report_config = ReportConfig(
                title=report_data.get('title', 'Downloaded Report'),
                sections=report_data.get('sections', []),
                format=format_type
            )
            
            result = self.visualization_engine.generate_report(report_config)
            
            if not result['success']:
                return Response({
                    'error': result.get('error', 'Report generation failed')
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Prepare file response
            content = result['content']
            filename = f"bi_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format_type}"
            
            if format_type == 'pdf':
                # For PDF, content is base64 encoded
                import base64
                pdf_content = base64.b64decode(content)
                response = HttpResponse(pdf_content, content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                return response
            elif format_type == 'csv':
                response = HttpResponse(content, content_type='text/csv')
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                return response
            elif format_type == 'html':
                response = HttpResponse(content, content_type='text/html')
                response['Content-Disposition'] = f'attachment; filename="{filename}"'
                return response
            else:
                return Response({
                    'error': f'Unsupported format: {format_type}'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            logger.error(f"Error downloading report: {e}")
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@method_decorator(csrf_exempt, name='dispatch')
class DataValidationView(APIView):
    """API endpoint for data validation and schema checking"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """Get available data schema and validation rules"""
        try:
            # This would return the available data schema
            # For now, return a mock schema
            schema = {
                'available_metrics': [
                    'revenue', 'net_profit', 'total_expense', 'labor_expense',
                    'maintenance_expense', 'material_cost', 'quantity', 'sale_price',
                    'customer_count', 'project_count', 'completion_rate', 'duration'
                ],
                'available_filters': [
                    'region', 'product', 'customer_type', 'project_type', 'status'
                ],
                'available_time_periods': [
                    'today', 'yesterday', 'this_week', 'last_week',
                    'this_month', 'last_month', 'this_quarter', 'last_quarter',
                    'this_year', 'last_year', 'ytd', 'qtd', 'mtd'
                ],
                'available_aggregations': [
                    'sum', 'average', 'count', 'maximum', 'minimum', 'median'
                ],
                'available_chart_types': [
                    'line', 'bar', 'pie', 'scatter', 'area', 'histogram'
                ],
                'available_report_sections': [
                    'executive_summary', 'kpi_summary', 'trend_analysis',
                    'customer_analysis', 'forecast', 'anomaly_analysis'
                ]
            }
            
            return Response({
                'success': True,
                'schema': schema,
                'last_updated': datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error getting data schema: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def post(self, request):
        """Validate query against available data schema"""
        try:
            data = request.data
            query = data.get('query', '').strip()
            
            if not query:
                return Response({
                    'error': 'Query is required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Parse query and validate
            nlq_parser = NLQParser()
            parsed_query = nlq_parser.parse(query)
            
            # Validate against schema
            validation_result = self._validate_parsed_query(parsed_query)
            
            return Response({
                'success': True,
                'query': query,
                'validation': validation_result,
                'parsed_query': {
                    'query_type': parsed_query.query_type.value,
                    'confidence': parsed_query.confidence
                }
            })
            
        except Exception as e:
            logger.error(f"Error validating query: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _validate_parsed_query(self, parsed_query) -> Dict[str, Any]:
        """Validate parsed query against available data schema"""
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'data_available': True
        }
        
        # Check if metrics are available
        available_metrics = [
            'revenue', 'net_profit', 'total_expense', 'labor_expense',
            'maintenance_expense', 'material_cost', 'quantity', 'sale_price',
            'customer_count', 'project_count', 'completion_rate', 'duration'
        ]
        
        for metric in parsed_query.metrics:
            if metric.name not in available_metrics:
                validation_result['errors'].append(f"Metric '{metric.name}' not available")
                validation_result['is_valid'] = False
                validation_result['data_available'] = False
        
        # Check if filters are valid
        available_filters = ['region', 'product', 'customer_type', 'project_type', 'status']
        
        for filter_spec in parsed_query.filters:
            if filter_spec.field not in available_filters:
                validation_result['warnings'].append(f"Filter field '{filter_spec.field}' may not be available")
        
        # Check confidence level
        if parsed_query.confidence < 0.5:
            validation_result['warnings'].append("Low confidence in query parsing")
        
        return validation_result


@method_decorator(csrf_exempt, name='dispatch')
class NLQExamplesView(APIView):
    """API endpoint for getting NLQ examples and help"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """Get NLQ examples and help"""
        try:
            examples = {
                'kpi_lookup': [
                    "What is our net profit for March 2024?",
                    "Show me the revenue for last quarter",
                    "What was our total expense this year?"
                ],
                'time_series': [
                    "Show monthly revenue trend for 2024",
                    "Display quarterly profit over the last 2 years",
                    "Chart the daily sales for this month"
                ],
                'comparison': [
                    "Compare revenue vs cost for East and West regions",
                    "Show profit comparison between last quarter and this quarter",
                    "Compare customer count by region"
                ],
                'aggregation': [
                    "Top 5 customers by revenue this year",
                    "Show highest expense categories",
                    "List the best performing regions"
                ],
                'filter': [
                    "Sales for ChromeX in North region between Jan and Mar 2025",
                    "Revenue for gold mining projects only",
                    "Profit for new customers in the last 6 months"
                ],
                'report': [
                    "Generate a PDF report of last quarter: summary KPIs, revenue trend, top 5 customers",
                    "Create comprehensive report with executive summary and trend analysis",
                    "Download monthly report with KPIs and charts"
                ],
                'forecast': [
                    "Forecast revenue next 3 months for East region",
                    "Predict profit for the next quarter",
                    "What will our sales be next year?"
                ]
            }
            
            help_text = """
            Natural Language Query (NLQ) Examples:
            
            You can ask questions in plain English about your business data. The system supports:
            
            1. KPI Lookups: Ask about specific metrics like profit, revenue, costs
            2. Time Series: Request trends and charts over time periods
            3. Comparisons: Compare metrics across different groups or time periods
            4. Aggregations: Get top/bottom lists and summaries
            5. Filters: Query specific subsets of your data
            6. Reports: Generate comprehensive PDF reports with multiple sections
            7. Forecasts: Get predictions using machine learning models
            
            The system will automatically:
            - Parse your natural language query
            - Generate appropriate visualizations (charts, tables)
            - Provide downloadable reports in PDF/CSV format
            - Ensure all responses are based only on your actual data
            - Log all queries for audit and compliance
            
            If data is not available, the system will clearly state this and suggest alternatives.
            """
            
            return Response({
                'success': True,
                'examples': examples,
                'help_text': help_text,
                'supported_formats': ['PDF', 'CSV', 'HTML'],
                'supported_charts': ['line', 'bar', 'pie', 'scatter', 'area', 'histogram']
            })
            
        except Exception as e:
            logger.error(f"Error getting NLQ examples: {e}")
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
