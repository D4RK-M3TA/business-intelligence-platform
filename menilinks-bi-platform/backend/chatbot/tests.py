"""
Unit tests for the BI Chatbot
"""
import json
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch, MagicMock
from .services import BIChatbotService, IntentDetector, DataSourceManager, ResponseGenerator
from .models import ChatAudit

User = get_user_model()


class IntentDetectorTests(TestCase):
    """Test intent detection functionality"""
    
    def setUp(self):
        self.detector = IntentDetector()
    
    def test_kpi_lookup_intent(self):
        """Test KPI lookup intent detection"""
        queries = [
            "What is our net profit for March 2024?",
            "Show me the revenue for last month",
            "Get the sales data for Q1",
            "Tell me about our expenses"
        ]
        
        for query in queries:
            intent, confidence = self.detector.detect_intent(query)
            self.assertEqual(intent, 'kpi_lookup')
            self.assertGreater(confidence, 0.0)
    
    def test_forecast_intent(self):
        """Test forecast intent detection"""
        queries = [
            "What is the 3-month sales forecast?",
            "Predict revenue for next quarter",
            "Show me the forecast for the next 6 months"
        ]
        
        for query in queries:
            intent, confidence = self.detector.detect_intent(query)
            self.assertEqual(intent, 'forecast')
            self.assertGreater(confidence, 0.0)
    
    def test_whatif_intent(self):
        """Test what-if scenario intent detection"""
        queries = [
            "What if we increase labor cost by 10%?",
            "How would profit change if we reduce expenses?",
            "Simulate a 5% price increase"
        ]
        
        for query in queries:
            intent, confidence = self.detector.detect_intent(query)
            self.assertEqual(intent, 'whatif')
            self.assertGreater(confidence, 0.0)
    
    def test_anomaly_intent(self):
        """Test anomaly explanation intent detection"""
        queries = [
            "Explain the recent cost anomalies",
            "Why is this data point unusual?",
            "What caused this outlier?"
        ]
        
        for query in queries:
            intent, confidence = self.detector.detect_intent(query)
            self.assertEqual(intent, 'anomaly_explain')
            self.assertGreater(confidence, 0.0)
    
    def test_help_intent(self):
        """Test help intent detection"""
        queries = [
            "Help me understand the dashboard",
            "What can you do?",
            "How do I use this system?"
        ]
        
        for query in queries:
            intent, confidence = self.detector.detect_intent(query)
            self.assertEqual(intent, 'help')
            self.assertGreater(confidence, 0.0)
    
    def test_general_intent(self):
        """Test general intent for unrecognized queries"""
        query = "Hello world"
        intent, confidence = self.detector.detect_intent(query)
        self.assertEqual(intent, 'general')
        self.assertEqual(confidence, 0.0)


class ResponseGeneratorTests(TestCase):
    """Test response generation functionality"""
    
    def setUp(self):
        self.generator = ResponseGenerator()
    
    def test_kpi_response_formatting(self):
        """Test KPI response formatting"""
        data = {
            'success': True,
            'data': {'value': 1234567.89}
        }
        
        response = self.generator.format_kpi_response(data, 'Net_Profit', 'March 2024')
        self.assertIn('ZAR 1,234,567.89', response)
        self.assertIn('Net_Profit', response)
        self.assertIn('March 2024', response)
    
    def test_kpi_response_no_data(self):
        """Test KPI response when no data available"""
        data = {'success': True, 'data': {}}
        
        response = self.generator.format_kpi_response(data, 'Net_Profit', 'March 2024')
        self.assertIn("don't have data", response)
    
    def test_forecast_response_formatting(self):
        """Test forecast response formatting"""
        data = {
            'success': True,
            'data': {
                'forecast': [400000, 420000, 410000],
                'model_version': 'v1.2',
                'confidence': 0.87
            }
        }
        
        response = self.generator.format_forecast_response(data, 3)
        self.assertIn('M1: ZAR 400,000', response)
        self.assertIn('v1.2', response)
        self.assertIn('87%', response)
    
    def test_forecast_low_confidence(self):
        """Test forecast response with low confidence"""
        data = {
            'success': True,
            'data': {
                'forecast': [400000, 420000, 410000],
                'model_version': 'v1.2',
                'confidence': 0.55
            }
        }
        
        response = self.generator.format_forecast_response(data, 3)
        self.assertIn('Low confidence', response)
    
    def test_whatif_response_formatting(self):
        """Test what-if scenario response formatting"""
        data = {
            'success': True,
            'data': {
                'baseline': {'value': 1000000},
                'scenario': {'value': 1100000},
                'delta': {'percentage': 10.0},
                'model_version': 'v1.2',
                'confidence': 0.78
            }
        }
        
        response = self.generator.format_whatif_response(data)
        self.assertIn('ZAR 1,000,000', response)
        self.assertIn('ZAR 1,100,000', response)
        self.assertIn('+10.0%', response)
        self.assertIn('v1.2', response)
        self.assertIn('78%', response)


class BIChatbotServiceTests(TestCase):
    """Test the main chatbot service"""
    
    def setUp(self):
        self.service = BIChatbotService()
        self.user_id = "test_user_123"
        self.session_id = "test_session_456"
    
    @patch('chatbot.services.DataSourceManager')
    def test_kpi_lookup_handling(self, mock_data_manager):
        """Test KPI lookup handling"""
        # Mock successful KPI data response
        mock_data_manager.return_value.get_kpi_data.return_value = {
            'success': True,
            'data': {'value': 1234567.89},
            'source': '/api/kpi?name=Net_Profit&period=2024-03'
        }
        
        response = self.service.process_query(
            user_id=self.user_id,
            session_id=self.session_id,
            message="What is our net profit for March 2024?"
        )
        
        self.assertIn('reply', response)
        self.assertIn('sources', response)
        self.assertIn('model_version', response)
        self.assertIn('confidence', response)
        self.assertEqual(response['intent'], 'kpi_lookup')
    
    @patch('chatbot.services.DataSourceManager')
    def test_forecast_handling(self, mock_data_manager):
        """Test forecast handling"""
        # Mock successful forecast response
        mock_data_manager.return_value.get_sales_forecast.return_value = {
            'success': True,
            'data': {
                'forecast': [400000, 420000, 410000],
                'model_version': 'v1.2',
                'confidence': 0.87
            },
            'source': '/api/forecast-sales:horizon=3&region=All'
        }
        
        response = self.service.process_query(
            user_id=self.user_id,
            session_id=self.session_id,
            message="What is the 3-month sales forecast?"
        )
        
        self.assertIn('reply', response)
        self.assertIn('sources', response)
        self.assertEqual(response['intent'], 'forecast')
    
    @patch('chatbot.services.DataSourceManager')
    def test_whatif_handling(self, mock_data_manager):
        """Test what-if scenario handling"""
        # Mock successful scenario response
        mock_data_manager.return_value.run_whatif_scenario.return_value = {
            'success': True,
            'data': {
                'baseline': {'value': 1000000},
                'scenario': {'value': 1100000},
                'delta': {'percentage': 10.0},
                'model_version': 'v1.2',
                'confidence': 0.78
            },
            'source': '/api/whatif:target=Net_Profit'
        }
        
        response = self.service.process_query(
            user_id=self.user_id,
            session_id=self.session_id,
            message="What if we increase labor cost by 10%?"
        )
        
        self.assertIn('reply', response)
        self.assertIn('sources', response)
        self.assertEqual(response['intent'], 'whatif')
    
    def test_help_handling(self):
        """Test help handling"""
        response = self.service.process_query(
            user_id=self.user_id,
            session_id=self.session_id,
            message="Help me understand the system"
        )
        
        self.assertIn('reply', response)
        self.assertEqual(response['intent'], 'help')
        self.assertGreater(response['confidence'], 0.8)
    
    def test_general_handling(self):
        """Test general query handling"""
        response = self.service.process_query(
            user_id=self.user_id,
            session_id=self.session_id,
            message="Hello world"
        )
        
        self.assertIn('reply', response)
        self.assertEqual(response['intent'], 'general')
        self.assertEqual(response['confidence'], 0.0)
    
    def test_error_handling(self):
        """Test error handling"""
        # Mock an exception in the service
        with patch.object(self.service.intent_detector, 'detect_intent', side_effect=Exception("Test error")):
            response = self.service.process_query(
                user_id=self.user_id,
                session_id=self.session_id,
                message="Test message"
            )
            
            self.assertIn('reply', response)
            self.assertIn('error', response['reply'].lower())
            self.assertEqual(response['intent'], 'error')


class ChatViewTests(APITestCase):
    """Test the chat API endpoint"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_login(self.user)
        self.url = reverse('chatbot:chat')
    
    @patch('chatbot.views.BIChatbotService')
    def test_chat_endpoint_success(self, mock_service):
        """Test successful chat request"""
        # Mock service response
        mock_service.return_value.process_query.return_value = {
            'reply': 'Test response',
            'sources': ['/api/test'],
            'model_version': 'v1.0',
            'confidence': 0.9,
            'intent': 'kpi_lookup',
            'processing_time': 0.5
        }
        
        data = {
            'session_id': 'test_session',
            'message': 'What is our net profit?'
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('reply', response.data)
        self.assertIn('sources', response.data)
        self.assertIn('model_version', response.data)
        self.assertIn('confidence', response.data)
    
    def test_chat_endpoint_no_message(self):
        """Test chat endpoint with no message"""
        data = {
            'session_id': 'test_session',
            'message': ''
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_chat_endpoint_invalid_data(self):
        """Test chat endpoint with invalid data"""
        data = {
            'session_id': 'test_session'
            # Missing message
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    @patch('chatbot.views.BIChatbotService')
    def test_chat_endpoint_service_error(self, mock_service):
        """Test chat endpoint when service throws error"""
        # Mock service to throw exception
        mock_service.return_value.process_query.side_effect = Exception("Service error")
        
        data = {
            'session_id': 'test_session',
            'message': 'Test message'
        }
        
        response = self.client.post(self.url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn('error', response.data)
        self.assertIn('reply', response.data)


class ChatAuditTests(TestCase):
    """Test chat audit logging"""
    
    def setUp(self):
        self.user_id = "test_user_123"
        self.session_id = "test_session_456"
    
    def test_audit_entry_creation(self):
        """Test audit entry creation"""
        audit_entry = ChatAudit.objects.create(
            user_id=self.user_id,
            session_id=self.session_id,
            query_text="What is our net profit?",
            response_text="The net profit is ZAR 1,234,567.89",
            detected_intent="kpi_lookup",
            model_version="v1.0",
            confidence=0.9,
            data_sources=['/api/kpi?name=Net_Profit'],
            processing_time=0.5
        )
        
        self.assertEqual(audit_entry.user_id, self.user_id)
        self.assertEqual(audit_entry.session_id, self.session_id)
        self.assertEqual(audit_entry.detected_intent, "kpi_lookup")
        self.assertEqual(audit_entry.model_version, "v1.0")
        self.assertEqual(audit_entry.confidence, 0.9)
        self.assertFalse(audit_entry.error_occurred)
    
    def test_audit_entry_with_error(self):
        """Test audit entry creation with error"""
        audit_entry = ChatAudit.objects.create(
            user_id=self.user_id,
            session_id=self.session_id,
            query_text="Test query",
            response_text="Error: Service unavailable",
            detected_intent="error",
            error_occurred=True,
            error_message="Service unavailable"
        )
        
        self.assertTrue(audit_entry.error_occurred)
        self.assertEqual(audit_entry.error_message, "Service unavailable")
        self.assertEqual(audit_entry.detected_intent, "error")


class DataSourceManagerTests(TestCase):
    """Test data source manager"""
    
    def setUp(self):
        self.manager = DataSourceManager()
    
    @patch('requests.Session.get')
    def test_kpi_data_fetch_success(self, mock_get):
        """Test successful KPI data fetch"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'kpi': 'Net_Profit',
            'value': 1234567.89,
            'period': '2024-03'
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        result = self.manager.get_kpi_data('Net_Profit', '2024-03')
        
        self.assertTrue(result['success'])
        self.assertIn('data', result)
        self.assertIn('source', result)
    
    @patch('requests.Session.get')
    def test_kpi_data_fetch_error(self, mock_get):
        """Test KPI data fetch error"""
        # Mock error response
        mock_get.side_effect = Exception("Network error")
        
        result = self.manager.get_kpi_data('Net_Profit', '2024-03')
        
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertIn('source', result)
    
    @patch('requests.Session.post')
    def test_forecast_fetch_success(self, mock_post):
        """Test successful forecast fetch"""
        # Mock successful response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'forecast': [400000, 420000, 410000],
            'model_version': 'v1.2',
            'confidence': 0.87
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        result = self.manager.get_sales_forecast(3, 'All')
        
        self.assertTrue(result['success'])
        self.assertIn('data', result)
        self.assertIn('source', result)


if __name__ == '__main__':
    import django
    django.setup()
    import unittest
    unittest.main()
