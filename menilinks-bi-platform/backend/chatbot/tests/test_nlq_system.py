"""
Comprehensive tests for the Natural Language Query (NLQ) & Auto-Report Generator system
"""
import json
import unittest
from unittest.mock import Mock, patch, MagicMock
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import datetime, timedelta
from .nlq_parser import NLQParser, QueryType, TimeRange, MetricSpec, FilterSpec
from .query_builder import QueryBuilder
from .visualization_engine import VisualizationEngine, ChartConfig, TableConfig, ReportConfig
from .services import BIChatbotService


class NLQParserTests(TestCase):
    """Test cases for the NLQ Parser"""
    
    def setUp(self):
        self.parser = NLQParser()
    
    def test_kpi_lookup_parsing(self):
        """Test parsing of KPI lookup queries"""
        test_cases = [
            ("What is our net profit for March 2024?", QueryType.KPI_LOOKUP, "net_profit"),
            ("Show me the revenue for last quarter", QueryType.KPI_LOOKUP, "revenue"),
            ("What was our total expense this year?", QueryType.KPI_LOOKUP, "total_expense"),
        ]
        
        for query, expected_type, expected_metric in test_cases:
            with self.subTest(query=query):
                parsed = self.parser.parse(query)
                self.assertEqual(parsed.query_type, expected_type)
                self.assertTrue(any(metric.name == expected_metric for metric in parsed.metrics))
                self.assertGreater(parsed.confidence, 0.5)
    
    def test_time_series_parsing(self):
        """Test parsing of time series queries"""
        test_cases = [
            ("Show monthly revenue trend for 2024", QueryType.TIME_SERIES),
            ("Display quarterly profit over the last 2 years", QueryType.TIME_SERIES),
            ("Chart the daily sales for this month", QueryType.TIME_SERIES),
        ]
        
        for query, expected_type in test_cases:
            with self.subTest(query=query):
                parsed = self.parser.parse(query)
                self.assertEqual(parsed.query_type, expected_type)
                self.assertIsNotNone(parsed.time_range)
                self.assertGreater(parsed.confidence, 0.5)
    
    def test_comparison_parsing(self):
        """Test parsing of comparison queries"""
        test_cases = [
            ("Compare revenue vs cost for East and West regions", QueryType.COMPARISON),
            ("Show profit comparison between last quarter and this quarter", QueryType.COMPARISON),
            ("Compare customer count by region", QueryType.COMPARISON),
        ]
        
        for query, expected_type in test_cases:
            with self.subTest(query=query):
                parsed = self.parser.parse(query)
                self.assertEqual(parsed.query_type, expected_type)
                self.assertGreater(parsed.confidence, 0.5)
    
    def test_aggregation_parsing(self):
        """Test parsing of aggregation queries"""
        test_cases = [
            ("Top 5 customers by revenue this year", QueryType.AGGREGATION),
            ("Show highest expense categories", QueryType.AGGREGATION),
            ("List the best performing regions", QueryType.AGGREGATION),
        ]
        
        for query, expected_type in test_cases:
            with self.subTest(query=query):
                parsed = self.parser.parse(query)
                self.assertEqual(parsed.query_type, expected_type)
                self.assertGreater(parsed.confidence, 0.5)
    
    def test_report_parsing(self):
        """Test parsing of report generation queries"""
        test_cases = [
            ("Generate a PDF report of last quarter: summary KPIs, revenue trend, top 5 customers", QueryType.REPORT),
            ("Create comprehensive report with executive summary and trend analysis", QueryType.REPORT),
            ("Download monthly report with KPIs and charts", QueryType.REPORT),
        ]
        
        for query, expected_type in test_cases:
            with self.subTest(query=query):
                parsed = self.parser.parse(query)
                self.assertEqual(parsed.query_type, expected_type)
                self.assertIsNotNone(parsed.report_sections)
                self.assertGreater(parsed.confidence, 0.5)
    
    def test_time_range_extraction(self):
        """Test time range extraction"""
        test_cases = [
            ("Show data for March 2024", "2024-03-01", "2024-03-31"),
            ("Last quarter data", None, None),  # Relative period
            ("Data from 2024", "2024-01-01", "2024-12-31"),
        ]
        
        for query, expected_start, expected_end in test_cases:
            with self.subTest(query=query):
                parsed = self.parser.parse(query)
                if expected_start and expected_end:
                    self.assertIsNotNone(parsed.time_range)
                    self.assertEqual(parsed.time_range.start_date.strftime('%Y-%m-%d'), expected_start)
                    self.assertEqual(parsed.time_range.end_date.strftime('%Y-%m-%d'), expected_end)
    
    def test_filter_extraction(self):
        """Test filter extraction"""
        query = "Sales for ChromeX in North region between Jan and Mar 2025"
        parsed = self.parser.parse(query)
        
        self.assertGreater(len(parsed.filters), 0)
        # Should extract region filter
        region_filters = [f for f in parsed.filters if f.field == 'region']
        self.assertGreater(len(region_filters), 0)
    
    def test_confidence_calculation(self):
        """Test confidence score calculation"""
        # High confidence query
        high_conf_query = "What is our net profit for March 2024?"
        parsed_high = self.parser.parse(high_conf_query)
        self.assertGreater(parsed_high.confidence, 0.7)
        
        # Low confidence query
        low_conf_query = "Random gibberish text"
        parsed_low = self.parser.parse(low_conf_query)
        self.assertLess(parsed_low.confidence, 0.5)


class QueryBuilderTests(TestCase):
    """Test cases for the Query Builder"""
    
    def setUp(self):
        self.query_builder = QueryBuilder()
        self.parser = NLQParser()
    
    @patch('chatbot.query_builder.QueryBuilder._get_model_class')
    def test_kpi_query_building(self, mock_get_model):
        """Test building KPI queries"""
        # Mock the model class
        mock_model = Mock()
        mock_model.objects.all.return_value.aggregate.return_value = {'value': 1000000}
        mock_get_model.return_value = mock_model
        
        query = "What is our net profit for March 2024?"
        parsed = self.parser.parse(query)
        result = self.query_builder.build_query(parsed)
        
        self.assertEqual(result['query_type'], 'kpi_lookup')
        self.assertEqual(result['metric'], 'net_profit')
        self.assertEqual(result['value'], 1000000)
        self.assertEqual(result['unit'], 'ZAR')
        self.assertGreater(result['confidence'], 0.5)
    
    @patch('chatbot.query_builder.QueryBuilder._get_model_class')
    def test_time_series_query_building(self, mock_get_model):
        """Test building time series queries"""
        # Mock the model class
        mock_model = Mock()
        mock_queryset = Mock()
        mock_queryset.annotate.return_value.values.return_value.annotate.return_value.order_by.return_value = [
            {'time_period': datetime(2024, 1, 1), 'value': 100000},
            {'time_period': datetime(2024, 2, 1), 'value': 120000}
        ]
        mock_model.objects.all.return_value = mock_queryset
        mock_get_model.return_value = mock_model
        
        query = "Show monthly revenue trend for 2024"
        parsed = self.parser.parse(query)
        result = self.query_builder.build_query(parsed)
        
        self.assertEqual(result['query_type'], 'time_series')
        self.assertIn('data_points', result)
        self.assertGreater(len(result['data_points']), 0)
    
    def test_error_handling(self):
        """Test error handling in query building"""
        # Test with invalid query
        parsed = Mock()
        parsed.query_type = "invalid_type"
        
        result = self.query_builder.build_query(parsed)
        
        self.assertIn('error', result)
        self.assertEqual(result['confidence'], 0.0)


class VisualizationEngineTests(TestCase):
    """Test cases for the Visualization Engine"""
    
    def setUp(self):
        self.engine = VisualizationEngine()
    
    def test_chart_generation(self):
        """Test chart generation"""
        chart_config = ChartConfig(
            chart_type='line',
            title='Test Chart',
            x_axis='date',
            y_axis='value',
            data=[
                {'date': '2024-01-01', 'value': 100},
                {'date': '2024-02-01', 'value': 120}
            ]
        )
        
        result = self.engine.generate_chart(chart_config)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['chart_type'], 'line')
        self.assertEqual(result['title'], 'Test Chart')
        self.assertIn('data', result)
    
    def test_table_generation(self):
        """Test table generation"""
        table_config = TableConfig(
            title='Test Table',
            headers=['Name', 'Value'],
            data=[
                ['Item 1', 100],
                ['Item 2', 200]
            ]
        )
        
        result = self.engine.generate_table(table_config)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['title'], 'Test Table')
        self.assertEqual(result['headers'], ['Name', 'Value'])
        self.assertEqual(len(result['data']), 2)
    
    def test_report_generation(self):
        """Test report generation"""
        report_config = ReportConfig(
            title='Test Report',
            sections=[
                {
                    'type': 'kpi',
                    'title': 'Test KPI',
                    'kpi_data': {'revenue': 1000000}
                }
            ],
            format='html'
        )
        
        result = self.engine.generate_report(report_config)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['format'], 'html')
        self.assertEqual(result['title'], 'Test Report')
        self.assertIn('content', result)


class BIChatbotServiceTests(TestCase):
    """Test cases for the enhanced BIChatbotService"""
    
    def setUp(self):
        self.service = BIChatbotService()
    
    @patch('chatbot.services.BIChatbotService._handle_enhanced_query')
    def test_enhanced_query_processing(self, mock_handle_enhanced):
        """Test enhanced query processing"""
        mock_handle_enhanced.return_value = {
            'reply': 'Test response',
            'sources': ['test_source'],
            'model_version': '2.0',
            'confidence': 0.9,
            'visualizations': [],
            'tables': [],
            'reports': [],
            'data_available': True
        }
        
        response = self.service.process_query(
            user_id='test_user',
            session_id='test_session',
            message='What is our net profit for March 2024?'
        )
        
        self.assertEqual(response['reply'], 'Test response')
        self.assertEqual(response['model_version'], '2.0')
        self.assertEqual(response['confidence'], 0.9)
        self.assertTrue(response['data_available'])
    
    @patch('chatbot.services.BIChatbotService._handle_legacy_query')
    def test_legacy_query_fallback(self, mock_handle_legacy):
        """Test fallback to legacy query processing"""
        mock_handle_legacy.return_value = {
            'reply': 'Legacy response',
            'sources': [],
            'model_version': '1.0',
            'confidence': 0.5
        }
        
        response = self.service.process_query(
            user_id='test_user',
            session_id='test_session',
            message='Random gibberish text'
        )
        
        self.assertEqual(response['reply'], 'Legacy response')
        self.assertEqual(response['model_version'], '1.0')
    
    def test_error_handling(self):
        """Test error handling in query processing"""
        response = self.service.process_query(
            user_id='test_user',
            session_id='test_session',
            message=''
        )
        
        self.assertIn('error', response)
        self.assertFalse(response['data_available'])


class APIEndpointTests(TestCase):
    """Test cases for API endpoints"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_enhanced_chat_endpoint(self):
        """Test the enhanced chat endpoint"""
        response = self.client.post('/api/v1/chatbot/chat/enhanced/', {
            'message': 'What is our net profit for March 2024?',
            'session_id': 'test_session'
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('reply', data)
        self.assertIn('confidence', data)
        self.assertIn('query_type', data)
        self.assertIn('data_available', data)
    
    def test_nlq_parser_endpoint(self):
        """Test the NLQ parser endpoint"""
        response = self.client.post('/api/v1/chatbot/nlq/parse/', {
            'query': 'What is our net profit for March 2024?'
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('parsed_query', data)
        self.assertEqual(data['parsed_query']['query_type'], 'kpi_lookup')
    
    def test_visualization_endpoint(self):
        """Test the visualization endpoint"""
        response = self.client.post('/api/v1/chatbot/visualization/', {
            'type': 'chart',
            'chart_type': 'line',
            'title': 'Test Chart',
            'x_axis': 'date',
            'y_axis': 'value',
            'data': [
                {'date': '2024-01-01', 'value': 100},
                {'date': '2024-02-01', 'value': 120}
            ]
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['chart_type'], 'line')
    
    def test_data_validation_endpoint(self):
        """Test the data validation endpoint"""
        response = self.client.get('/api/v1/chatbot/data/validate/')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('schema', data)
        self.assertIn('available_metrics', data['schema'])
    
    def test_nlq_examples_endpoint(self):
        """Test the NLQ examples endpoint"""
        response = self.client.get('/api/v1/chatbot/nlq/examples/')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertIn('examples', data)
        self.assertIn('help_text', data)


class IntegrationTests(TestCase):
    """Integration tests for the complete NLQ system"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    @patch('chatbot.query_builder.QueryBuilder._get_model_class')
    def test_complete_nlq_workflow(self, mock_get_model):
        """Test complete NLQ workflow from query to response"""
        # Mock the model class
        mock_model = Mock()
        mock_model.objects.all.return_value.aggregate.return_value = {'value': 1000000}
        mock_get_model.return_value = mock_model
        
        # Test the complete workflow
        response = self.client.post('/api/v1/chatbot/chat/enhanced/', {
            'message': 'What is our net profit for March 2024?',
            'session_id': 'test_session'
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Verify response structure
        self.assertIn('reply', data)
        self.assertIn('confidence', data)
        self.assertIn('query_type', data)
        self.assertIn('data_available', data)
        self.assertIn('sources', data)
        self.assertIn('model_version', data)
        
        # Verify it's using the enhanced system
        self.assertEqual(data['model_version'], '2.0')
        self.assertEqual(data['query_type'], 'kpi_lookup')
    
    def test_error_handling_workflow(self):
        """Test error handling in the complete workflow"""
        response = self.client.post('/api/v1/chatbot/chat/enhanced/', {
            'message': '',  # Empty message
            'session_id': 'test_session'
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
    
    def test_data_unavailable_workflow(self):
        """Test handling when data is not available"""
        response = self.client.post('/api/v1/chatbot/chat/enhanced/', {
            'message': 'Show me data that does not exist',
            'session_id': 'test_session'
        }, content_type='application/json')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Should indicate data is not available
        self.assertFalse(data['data_available'])
        self.assertIn('Data not available', data['reply'])


if __name__ == '__main__':
    unittest.main()
