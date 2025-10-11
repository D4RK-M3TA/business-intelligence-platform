"""
Enhanced Chatbot Service for Menilinks BI Platform
Handles intent detection, NLQ parsing, query building, visualization, and ensures no hallucination
"""
import json
import logging
import re
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from decimal import Decimal
import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from .models import ChatAudit, Intent, Entity
from .nlq_parser import NLQParser, ParsedQuery, QueryType
from .query_builder import QueryBuilder
from .visualization_engine import VisualizationEngine, ChartConfig, TableConfig, ReportConfig

logger = logging.getLogger(__name__)

User = get_user_model()


class IntentDetector:
    """Detects user intent from natural language queries"""
    
    def __init__(self):
        # Enhanced intent patterns with more natural language support
        # Order matters - more specific patterns should come first
        self.intent_patterns = {
            'kpi_lookup': [
                # Direct KPI patterns
                r'\b(what is|show me|get|display|tell me).*(net profit|revenue|sales|cost|expense|kpi|metric)',
                r'\b(net profit|revenue|sales|cost|expense).*(for|in|during|this|last|previous)',
                r'\b(how much|what was).*(profit|revenue|sales|cost)',
                r'\b(profit|revenue|sales|cost).*(march|april|may|june|july|august|september|october|november|december)',
                r'\b(profit|revenue|sales|cost).*(202[0-9]|202[0-9])',
                # Natural language variations
                r'\b(whats|what\'s).*(our).*(profit|revenue|sales|cost)',
                r'\b(how).*(are).*(we).*(doing).*(profit|revenue|sales)',
                r'\b(what).*(are).*(our).*(numbers).*(profit|revenue|sales)',
                r'\b(show).*(me).*(the).*(profit|revenue|sales|cost)',
                r'\b(tell).*(me).*(about).*(our).*(profit|revenue|sales)',
                r'\b(how).*(are).*(we).*(doing).*(with).*(sales|revenue|profit)',
                r'\b(what).*(are).*(our).*(sales|revenue|profit).*(numbers)',
                r'\b(how).*(is).*(our).*(performance).*(sales|revenue|profit)',
            ],
            'forecast': [
                # Direct forecast patterns
                r'\b(forecast|predict|projection|future|next|upcoming).*(sales|revenue|profit|cost)',
                r'\b(what will|how much will).*(be|happen|cost)',
                r'\b(sales|revenue|profit|cost).*(forecast|prediction|projection)',
                r'\b(3 month|6 month|12 month|quarterly|annual).*(forecast|prediction)',
                r'\b(forecast|predict).*(sales|revenue|profit|cost).*(next|future|upcoming)',
                r'\b(sales|revenue|profit|cost).*(forecast|prediction).*(next|future|upcoming)',
                r'\b(what is).*(3 month|6 month|12 month|quarterly|annual).*(forecast|prediction)',
                r'\b(what is).*(sales|revenue|profit|cost).*(forecast|prediction)',
                # Natural language variations
                r'\b(whats|what\'s).*(recent|latest|current).*(forecast|prediction)',
                r'\b(show|give|tell).*(me).*(forecast|prediction)',
                r'\b(forecast|prediction).*(for).*(recent|latest|current)',
                r'\b(recent|latest|current).*(forecast|prediction)',
                r'\b(what).*(forecast|prediction).*(do).*(we).*(have)',
                r'\b(how).*(are).*(we).*(looking).*(forward)',
                r'\b(what).*(can).*(we).*(expect).*(next)',
            ],
            'whatif': [
                # Direct what-if patterns
                r'\b(what if|if we|suppose|assume|scenario).*(increase|decrease|change|reduce|add)',
                r'\b(how would|what would happen).*(if|when)',
                r'\b(simulate|simulation|scenario).*(cost|price|labor|maintenance)',
                r'\b(impact|effect).*(of|on).*(change|increase|decrease)',
                # Natural language variations
                r'\b(what).*(happens).*(if).*(we).*(increase|decrease|change)',
                r'\b(how).*(would).*(it).*(affect).*(us)',
                r'\b(what).*(if).*(we).*(change).*(cost|price|labor)',
                r'\b(imagine).*(we).*(increase|decrease).*(cost)',
                r'\b(suppose).*(we).*(change).*(something)',
            ],
            'anomaly_explain': [
                # Direct anomaly patterns
                r'\b(anomaly|outlier|unusual|strange|weird).*(explain|why|what|detect)',
                r'\b(why is|what caused|explain).*(high|low|unusual|strange)',
                r'\b(detected|found).*(anomaly|outlier|issue)',
                r'\b(anomaly|outlier).*(score|detection|explanation)',
                # Natural language variations
                r'\b(what).*(caused).*(the).*(anomaly|issue|problem)',
                r'\b(why).*(is).*(this).*(unusual|strange|weird)',
                r'\b(explain).*(the).*(anomaly|outlier|issue)',
                r'\b(what).*(went).*(wrong)',
                r'\b(why).*(are).*(the).*(numbers).*(unusual)',
            ],
            'data_upload': [
                # Direct upload patterns
                r'\b(upload|import|add|load).*(data|file|csv|excel)',
                r'\b(new|additional).*(data|file|information)',
                r'\b(process|ingest).*(file|data)',
                # Natural language variations
                r'\b(how).*(do).*(i).*(upload|add).*(data)',
                r'\b(can).*(i).*(add).*(new).*(data)',
                r'\b(what).*(files).*(can).*(i).*(upload)',
            ],
            'help': [
                # Direct help patterns
                r'\b(help|assist|support|guide|how to|what can)',
                r'\b(what|how|when|where|why).*(can|do|use|work)',
                r'\b(commands|features|capabilities|functions)',
                # Natural language variations
                r'\b(what).*(can).*(you).*(do)',
                r'\b(how).*(do).*(i).*(use).*(this)',
                r'\b(what).*(are).*(your).*(features)',
                r'\b(help).*(me)',
            ]
        }
        
        # Keyword-based intent detection for fallback
        self.intent_keywords = {
            'forecast': ['forecast', 'predict', 'prediction', 'future', 'next', 'upcoming', 'projection', 'expect', 'looking forward'],
            'kpi_lookup': ['profit', 'revenue', 'sales', 'cost', 'expense', 'kpi', 'metric', 'numbers', 'performance'],
            'whatif': ['what if', 'if we', 'suppose', 'assume', 'scenario', 'impact', 'effect', 'change', 'increase', 'decrease'],
            'anomaly_explain': ['anomaly', 'outlier', 'unusual', 'strange', 'weird', 'issue', 'problem', 'wrong', 'caused'],
            'data_upload': ['upload', 'import', 'add', 'load', 'data', 'file', 'csv', 'excel'],
            'help': ['help', 'assist', 'support', 'guide', 'how', 'what', 'can', 'do', 'use']
        }
    
    def detect_intent(self, query: str) -> Tuple[str, float]:
        """Detect intent from user query with confidence score using enhanced NLP"""
        query_lower = query.lower()
        max_confidence = 0.0
        detected_intent = 'general'
        
        # First, try pattern matching
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query_lower):
                    # Calculate confidence based on pattern match strength
                    confidence = self._calculate_confidence(query_lower, pattern)
                    if confidence > max_confidence:
                        max_confidence = confidence
                        detected_intent = intent
        
        # If no pattern match found or confidence is low, try keyword-based detection
        if max_confidence < 0.5:
            keyword_confidence = self._keyword_based_intent_detection(query_lower)
            if keyword_confidence['confidence'] > max_confidence:
                max_confidence = keyword_confidence['confidence']
                detected_intent = keyword_confidence['intent']
        
        return detected_intent, max_confidence
    
    def _keyword_based_intent_detection(self, query: str) -> Dict[str, Any]:
        """Fallback intent detection using keyword matching"""
        intent_scores = {}
        
        for intent, keywords in self.intent_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in query:
                    # Give higher weight to longer keywords and exact matches
                    weight = len(keyword.split()) * 0.3
                    if keyword in query:
                        score += weight
            
            intent_scores[intent] = score
        
        # Find the intent with highest score
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            best_score = intent_scores[best_intent]
            
            # Convert score to confidence (0.3 to 0.7 range for keyword-based)
            confidence = min(0.7, max(0.3, best_score * 0.2))
            
            return {
                'intent': best_intent if best_score > 0 else 'general',
                'confidence': confidence
            }
        
        return {'intent': 'general', 'confidence': 0.0}
    
    def _calculate_confidence(self, query: str, pattern: str) -> float:
        """Calculate confidence score for pattern match"""
        # Simple confidence calculation based on pattern complexity
        if re.search(pattern, query):
            # Base confidence
            confidence = 0.7
            
            # Boost for exact matches
            if pattern.replace(r'\b', '').replace(r'.*', '') in query:
                confidence += 0.2
            
            # Boost for multiple keywords
            keywords = pattern.replace(r'\b', '').replace(r'.*', '').split('|')
            keyword_matches = sum(1 for keyword in keywords if keyword in query)
            confidence += min(0.1 * keyword_matches, 0.3)
            
            # Boost for more specific patterns (forecast patterns)
            if 'forecast' in pattern or 'predict' in pattern:
                confidence += 0.1
            
            # Boost for time-based patterns
            if 'month' in pattern or 'quarterly' in pattern or 'annual' in pattern:
                confidence += 0.1
            
            return min(confidence, 1.0)
        return 0.0


class DataSourceManager:
    """Manages data sources and API calls to backend endpoints"""
    
    def __init__(self):
        self.base_url = getattr(settings, 'API_BASE_URL', 'http://localhost:8000/api/v1')
        self.session = requests.Session()
    
    def get_kpi_data(self, kpi_name: str, period: str = None) -> Dict[str, Any]:
        """Get KPI data from backend API"""
        try:
            url = f"{self.base_url}/analytics/kpi/"
            params = {'name': kpi_name}
            if period:
                params['period'] = period
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            return {
                'success': True,
                'data': response.json(),
                'source': f"/api/kpi?name={kpi_name}&period={period}" if period else f"/api/kpi?name={kpi_name}"
            }
        except Exception as e:
            logger.error(f"Error fetching KPI data: {e}")
            return {
                'success': False,
                'error': str(e),
                'source': f"/api/kpi?name={kpi_name}&period={period}" if period else f"/api/kpi?name={kpi_name}"
            }
    
    def get_sales_forecast(self, horizon_months: int = 3, region: str = None) -> Dict[str, Any]:
        """Get sales forecast from ML model endpoint"""
        try:
            url = f"{self.base_url}/ml/forecast-sales/"
            payload = {
                'horizon_months': horizon_months,
                'region': region or 'All',
                'features': {}
            }
            
            response = self.session.post(url, json=payload, timeout=15)
            response.raise_for_status()
            
            return {
                'success': True,
                'data': response.json(),
                'source': f"/api/forecast-sales:horizon={horizon_months}&region={region}"
            }
        except Exception as e:
            logger.error(f"Error fetching sales forecast: {e}")
            return {
                'success': False,
                'error': str(e),
                'source': f"/api/forecast-sales:horizon={horizon_months}&region={region}"
            }
    
    def get_project_duration_prediction(self, project_features: Dict[str, Any]) -> Dict[str, Any]:
        """Get project duration prediction from ML model"""
        try:
            url = f"{self.base_url}/ml/predict-duration/"
            payload = {'project_features': project_features}
            
            response = self.session.post(url, json=payload, timeout=15)
            response.raise_for_status()
            
            return {
                'success': True,
                'data': response.json(),
                'source': "/api/predict-duration"
            }
        except Exception as e:
            logger.error(f"Error fetching project prediction: {e}")
            return {
                'success': False,
                'error': str(e),
                'source': "/api/predict-duration"
            }
    
    def run_whatif_scenario(self, changes: Dict[str, float], target: str = "Net_Profit") -> Dict[str, Any]:
        """Run what-if scenario analysis"""
        try:
            url = f"{self.base_url}/scenarios/whatif/"
            payload = {
                'changes': changes,
                'target': target
            }
            
            response = self.session.post(url, json=payload, timeout=20)
            response.raise_for_status()
            
            return {
                'success': True,
                'data': response.json(),
                'source': f"/api/whatif:target={target}"
            }
        except Exception as e:
            logger.error(f"Error running what-if scenario: {e}")
            return {
                'success': False,
                'error': str(e),
                'source': f"/api/whatif:target={target}"
            }
    
    def get_anomalies(self, min_score: float = 0.7) -> Dict[str, Any]:
        """Get anomaly detection results"""
        try:
            # Try the chatbot-specific endpoint first
            url = f"{self.base_url}/analytics/anomalies/"
            params = {'min_score': min_score}
            
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # If it's a paginated response, extract the results
            if isinstance(data, dict) and 'results' in data:
                data = data['results']
            
            return {
                'success': True,
                'data': data,
                'source': f"/api/anomalies?min_score={min_score}"
            }
        except Exception as e:
            logger.error(f"Error fetching anomalies: {e}")
            return {
                'success': False,
                'error': str(e),
                'source': f"/api/anomalies?min_score={min_score}"
            }


class ResponseGenerator:
    """Generates natural language responses based on data and intent"""
    
    def __init__(self):
        self.response_templates = {
            'kpi_lookup': {
                'success': "The {kpi_name} for {period} was ZAR {value:,.2f}.",
                'no_data': "I don't have data for {kpi_name} for {period}. Please upload or query the dataset.",
                'error': "I couldn't retrieve the {kpi_name} data due to a technical issue."
            },
            'forecast': {
                'success': "Forecast for the next {horizon} months: {forecast_text}. Model v{model_version}, confidence {confidence:.0%}.",
                'low_confidence': "Low confidence ({confidence:.0%}). Consider running a model retrain or manual review. Forecast: {forecast_text}.",
                'no_data': "I don't have sufficient data to generate a forecast. Please upload more historical data.",
                'error': "I couldn't generate a forecast due to a technical issue."
            },
            'whatif': {
                'success': "Scenario analysis: {scenario_text}. Model v{model_version}, confidence {confidence:.0%}.",
                'low_confidence': "Low confidence ({confidence:.0%}). Consider manual review. {scenario_text}.",
                'no_data': "I don't have sufficient data to run this scenario. Please upload more data.",
                'error': "I couldn't run the scenario analysis due to a technical issue."
            },
            'anomaly_explain': {
                'success': "Anomaly explanation: {explanation}. Score: {score:.2f}, Top features: {features}.",
                'no_anomalies': "No significant anomalies detected in the current data.",
                'error': "I couldn't retrieve anomaly information due to a technical issue."
            }
        }
    
    def format_kpi_response(self, data: Dict[str, Any], kpi_name: str, period: str) -> str:
        """Format KPI lookup response"""
        if not data.get('success'):
            return self.response_templates['kpi_lookup']['error'].format(kpi_name=kpi_name)
        
        kpi_data = data['data']
        if 'value' not in kpi_data:
            return self.response_templates['kpi_lookup']['no_data'].format(kpi_name=kpi_name, period=period)
        
        value = kpi_data['value']
        return self.response_templates['kpi_lookup']['success'].format(
            kpi_name=kpi_name, period=period, value=value
        )
    
    def format_forecast_response(self, data: Dict[str, Any], horizon: int) -> str:
        """Format forecast response"""
        if not data.get('success'):
            return self.response_templates['forecast']['error']
        
        forecast_data = data['data']
        if 'forecast' not in forecast_data:
            return self.response_templates['forecast']['no_data']
        
        forecast_values = forecast_data['forecast']
        model_version = forecast_data.get('model_version', '1.0')
        confidence = forecast_data.get('confidence', 0.8)
        
        # Format forecast values
        forecast_text = ", ".join([f"M{i+1}: ZAR {val:,.0f}" for i, val in enumerate(forecast_values)])
        
        if confidence < 0.6:
            return self.response_templates['forecast']['low_confidence'].format(
                confidence=confidence, forecast_text=forecast_text
            )
        
        return self.response_templates['forecast']['success'].format(
            horizon=horizon, forecast_text=forecast_text, 
            model_version=model_version, confidence=confidence
        )
    
    def format_whatif_response(self, data: Dict[str, Any]) -> str:
        """Format what-if scenario response"""
        if not data.get('success'):
            return self.response_templates['whatif']['error']
        
        scenario_data = data['data']
        if 'scenario' not in scenario_data:
            return self.response_templates['whatif']['no_data']
        
        baseline = scenario_data.get('baseline', {})
        scenario = scenario_data.get('scenario', {})
        delta = scenario_data.get('delta', {})
        model_version = scenario_data.get('model_version', '1.0')
        confidence = scenario_data.get('confidence', 0.8)
        
        # Format scenario comparison
        scenario_text = f"Baseline: ZAR {baseline.get('value', 0):,.2f}, Scenario: ZAR {scenario.get('value', 0):,.2f}, Change: {delta.get('percentage', 0):+.1f}%"
        
        if confidence < 0.6:
            return self.response_templates['whatif']['low_confidence'].format(
                confidence=confidence, scenario_text=scenario_text
            )
        
        return self.response_templates['whatif']['success'].format(
            scenario_text=scenario_text, model_version=model_version, confidence=confidence
        )
    
    def format_anomaly_response(self, data: Dict[str, Any]) -> str:
        """Format anomaly explanation response"""
        if not data.get('success'):
            return self.response_templates['anomaly_explain']['error']
        
        anomalies = data['data']
        if not anomalies:
            return self.response_templates['anomaly_explain']['no_anomalies']
        
        # Get the most significant anomaly
        top_anomaly = max(anomalies, key=lambda x: x.get('score', 0))
        
        explanation = top_anomaly.get('explanation', 'Anomaly detected')
        score = top_anomaly.get('score', 0)
        top_features = top_anomaly.get('top_features', {})
        
        # Format top features
        features_text = ", ".join([f"{k}({v:.3f})" for k, v in list(top_features.items())[:3]])
        
        return self.response_templates['anomaly_explain']['success'].format(
            explanation=explanation, score=score, features=features_text
        )


class BIChatbotService:
    """Enhanced chatbot service that orchestrates NLQ parsing, query building, visualization, and response generation"""
    
    def __init__(self):
        self.intent_detector = IntentDetector()
        self.data_manager = DataSourceManager()
        self.response_generator = ResponseGenerator()
        # New NLQ components
        self.nlq_parser = NLQParser()
        self.query_builder = QueryBuilder()
        self.visualization_engine = VisualizationEngine()
    
    def process_query(self, user_id: str, session_id: str, message: str, 
                     user_role: str = None, ip_address: str = None, 
                     user_agent: str = None) -> Dict[str, Any]:
        """Enhanced query processing with NLQ capabilities"""
        start_time = datetime.now()
        
        try:
            # First, check if the query is relevant to our BI data
            if not self._is_query_relevant_to_bi_data(message):
                return {
                    'reply': "I'm a business intelligence assistant for the Menilinks Mining BI Platform. I can only help with questions related to:\n\n• **Financial Data**: Revenue, profit, costs, expenses, and budget analysis\n• **Sales & Customers**: Sales performance, customer analysis, and market trends\n• **Projects & Operations**: Project costs, duration predictions, and operational metrics\n• **Business KPIs**: Performance indicators, growth analysis, and benchmarking\n• **Data Analysis**: Reports, charts, forecasts, and what-if scenarios\n\nPlease ask me about your business data, metrics, or analysis needs instead of general knowledge questions.",
                    'sources': [],
                    'actions': [],
                    'model_version': '2.0',
                    'confidence': 0.0,
                    'intent': 'irrelevant_query',
                    'processing_time': (datetime.now() - start_time).total_seconds(),
                    'query_type': 'irrelevant',
                    'visualizations': [],
                    'tables': [],
                    'reports': [],
                    'data_available': False
                }
            
            # First, try enhanced NLQ parsing
            parsed_query = self.nlq_parser.parse(message)
            
            # If NLQ parsing has high confidence, use enhanced processing
            if parsed_query.confidence >= 0.5:
                response_data = self._handle_enhanced_query(parsed_query, message)
            else:
                # Fallback to traditional intent detection
                intent, confidence = self.intent_detector.detect_intent(message)
                response_data = self._handle_legacy_query(intent, message, confidence)
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Prepare enhanced response
            response = {
                'reply': response_data['reply'],
                'sources': response_data.get('sources', []),
                'actions': response_data.get('actions', []),
                'model_version': response_data.get('model_version', '1.0'),
                'confidence': response_data.get('confidence', parsed_query.confidence),
                'intent': response_data.get('intent', parsed_query.query_type.value),
                'processing_time': processing_time,
                # Enhanced response fields
                'query_type': parsed_query.query_type.value,
                'visualizations': response_data.get('visualizations', []),
                'tables': response_data.get('tables', []),
                'reports': response_data.get('reports', []),
                'data_available': response_data.get('data_available', True)
            }
            
            # Enhanced audit logging
            self._log_enhanced_audit_entry(
                user_id=user_id,
                session_id=session_id,
                user_role=user_role,
                query_text=message,
                parsed_query=parsed_query,
                response_data=response_data,
                processing_time=processing_time,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            
            # Log error audit entry
            self._log_audit_entry(
                user_id=user_id,
                session_id=session_id,
                user_role=user_role,
                query_text=message,
                response_text=f"Error: {str(e)}",
                detected_intent='error',
                error_occurred=True,
                error_message=str(e),
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            return {
                'reply': "I encountered an error processing your request. Please try again or contact support.",
                'sources': [],
                'actions': [],
                'model_version': '1.0',
                'confidence': 0.0,
                'intent': 'error',
                'processing_time': (datetime.now() - start_time).total_seconds(),
                'data_available': False
            }
    
    def _handle_enhanced_query(self, parsed_query: ParsedQuery, message: str) -> Dict[str, Any]:
        """Handle enhanced NLQ queries with visualization and reporting capabilities"""
        try:
            # Build query using the query builder
            query_result = self.query_builder.build_query(parsed_query)
            
            if 'error' in query_result:
                return {
                    'reply': f"Data not available: {query_result['error']}. Please upload or select available datasets.",
                    'sources': [],
                    'model_version': '2.0',
                    'confidence': 0.0,
                    'data_available': False
                }
            
            # Generate response based on query type
            if parsed_query.query_type == QueryType.REPORT:
                return self._handle_report_query(parsed_query, query_result)
            elif parsed_query.query_type == QueryType.TIME_SERIES:
                return self._handle_time_series_query(parsed_query, query_result)
            elif parsed_query.query_type == QueryType.COMPARISON:
                return self._handle_comparison_query(parsed_query, query_result)
            elif parsed_query.query_type == QueryType.AGGREGATION:
                return self._handle_aggregation_query(parsed_query, query_result)
            else:
                return self._handle_standard_query(parsed_query, query_result)
                
        except Exception as e:
            logger.error(f"Error handling enhanced query: {e}")
            return {
                'reply': f"Data not available: {str(e)}. Please upload or select available datasets.",
                'sources': [],
                'model_version': '2.0',
                'confidence': 0.0,
                'data_available': False
            }
    
    def _handle_legacy_query(self, intent: str, message: str, confidence: float) -> Dict[str, Any]:
        """Handle legacy queries using traditional intent detection"""
        if intent == 'kpi_lookup':
            return self._handle_kpi_lookup(message)
        elif intent == 'forecast':
            return self._handle_forecast(message)
        elif intent == 'whatif':
            return self._handle_whatif(message)
        elif intent == 'anomaly_explain':
            return self._handle_anomaly_explain(message)
        elif intent == 'data_upload':
            return self._handle_data_upload(message)
        elif intent == 'help':
            return self._handle_help(message)
        else:
            return self._handle_general(message)
    
    def _handle_report_query(self, parsed_query: ParsedQuery, query_result: Dict[str, Any]) -> Dict[str, Any]:
        """Handle report generation queries"""
        try:
            # Generate report sections
            report_sections = []
            
            for sub_query in query_result.get('sub_queries', []):
                section_data = self._process_report_section(sub_query)
                report_sections.append(section_data)
            
            # Generate the report
            report_config = ReportConfig(
                title=f"BI Report - {datetime.now().strftime('%Y-%m-%d')}",
                sections=report_sections,
                format='pdf'
            )
            
            report_result = self.visualization_engine.generate_report(report_config)
            
            if report_result['success']:
                return {
                    'reply': f"Generated comprehensive report with {len(report_sections)} sections. Report includes KPIs, trends, and analysis.",
                    'sources': [f"Report generated from {len(query_result.get('sub_queries', []))} data queries"],
                    'model_version': '2.0',
                    'confidence': parsed_query.confidence,
                    'reports': [report_result],
                    'data_available': True
                }
            else:
                return {
                    'reply': f"Data not available: {report_result.get('error', 'Report generation failed')}. Please upload or select available datasets.",
                    'sources': [],
                    'model_version': '2.0',
                    'confidence': 0.0,
                    'data_available': False
                }
                
        except Exception as e:
            logger.error(f"Error handling report query: {e}")
            return {
                'reply': f"Data not available: {str(e)}. Please upload or select available datasets.",
                'sources': [],
                'model_version': '2.0',
                'confidence': 0.0,
                'data_available': False
            }
    
    def _handle_time_series_query(self, parsed_query: ParsedQuery, query_result: Dict[str, Any]) -> Dict[str, Any]:
        """Handle time series queries with chart generation.
        If there's only a single data point (e.g., a question like "for March 2024"),
        prefer a bar/KPI style visualization over a line chart with one dot.
        """
        try:
            data_points = query_result.get('data_points', [])
            
            if not data_points:
                return {
                    'reply': f"Data not available: No time series data found for {parsed_query.metrics[0].name}. Please upload or select available datasets.",
                    'sources': [],
                    'model_version': '2.0',
                    'confidence': 0.0,
                    'data_available': False
                }
            
            # Choose chart type based on number of points
            metric_title = parsed_query.metrics[0].name.replace('_', ' ').title()
            if len(data_points) <= 1:
                # Use a bar to make a single period visible
                # Normalize x label for single point to a nice label (YYYY-MM)
                single_point = data_points[0]
                label = single_point.get('date') or 'Period'
                chart_data = [{ 'label': label[:7] if isinstance(label, str) else label, 'value': single_point.get('value', 0) }]
                chart_config = ChartConfig(
                    chart_type='bar',
                    title=f"{metric_title}",
                    x_axis='label',
                    y_axis='value',
                    data=chart_data
                )
            else:
                chart_config = ChartConfig(
                    chart_type='line',
                    title=f"{metric_title} Trend",
                    x_axis='date',
                    y_axis='value',
                    data=data_points
                )
            
            chart_result = self.visualization_engine.generate_chart(chart_config)
            
            # Format response
            metric_name = metric_title
            total_value = sum(point['value'] for point in data_points)
            
            reply = f"Here's the {metric_name} trend over time. Total: ZAR {total_value:,.2f}. "
            reply += f"Data points: {len(data_points)} periods."
            
            response = {
                'reply': reply,
                'sources': [f"Time series data for {metric_name}"],
                'model_version': '2.0',
                'confidence': parsed_query.confidence,
                'visualizations': [chart_result] if chart_result['success'] else [],
                'data_available': True
            }
            # Add KPI style data when a single point
            if len(data_points) == 1:
                response['kpis'] = { metric_name: float(data_points[0].get('value', 0)) }
            
            return response
            
        except Exception as e:
            logger.error(f"Error handling time series query: {e}")
            return {
                'reply': f"Data not available: {str(e)}. Please upload or select available datasets.",
                'sources': [],
                'model_version': '2.0',
                'confidence': 0.0,
                'data_available': False
            }
    
    def _handle_comparison_query(self, parsed_query: ParsedQuery, query_result: Dict[str, Any]) -> Dict[str, Any]:
        """Handle comparison queries with visualization"""
        try:
            comparisons = query_result.get('comparisons', [])
            
            if not comparisons:
                return {
                    'reply': f"Data not available: No comparison data found. Please upload or select available datasets.",
                    'sources': [],
                    'model_version': '2.0',
                    'confidence': 0.0,
                    'data_available': False
                }
            
            # Generate comparison chart
            chart_data = []
            for comp in comparisons:
                chart_data.append({
                    'group': comp.get('group', comp.get('metric', 'Unknown')),
                    'value': comp.get('value', 0)
                })
            
            # Generate title based on comparison metrics
            if parsed_query.comparison_metrics and len(parsed_query.comparison_metrics) > 1:
                metric_names = [m.name.replace('_', ' ').title() for m in parsed_query.comparison_metrics]
                title = f"Comparison: {' vs '.join(metric_names)}"
            elif len(parsed_query.metrics) > 1:
                metric_names = [m.name.replace('_', ' ').title() for m in parsed_query.metrics]
                title = f"Comparison: {' vs '.join(metric_names)}"
            else:
                title = f"Comparison: {parsed_query.metrics[0].name.replace('_', ' ').title()}"
            
            chart_config = ChartConfig(
                chart_type='bar',
                title=title,
                x_axis='group',
                y_axis='value',
                data=chart_data
            )
            
            chart_result = self.visualization_engine.generate_chart(chart_config)
            
            # Format response
            if len(comparisons) > 1:
                reply = "Comparison results: "
                for comp in comparisons:
                    group = comp.get('group', comp.get('metric', 'Unknown'))
                    value = comp.get('value', 0)
                    reply += f"{group}: ZAR {value:,.2f}; "
            else:
                reply = f"Comparison results for {parsed_query.metrics[0].name.replace('_', ' ').title()}: "
                for comp in comparisons:
                    group = comp.get('group', comp.get('metric', 'Unknown'))
                    value = comp.get('value', 0)
                    reply += f"{group}: ZAR {value:,.2f}; "
            
            return {
                'reply': reply,
                'sources': [f"Comparison data for {parsed_query.metrics[0].name}"],
                'model_version': '2.0',
                'confidence': parsed_query.confidence,
                'visualizations': [chart_result] if chart_result['success'] else [],
                'data_available': True
            }
            
        except Exception as e:
            logger.error(f"Error handling comparison query: {e}")
            return {
                'reply': f"Data not available: {str(e)}. Please upload or select available datasets.",
                'sources': [],
                'model_version': '2.0',
                'confidence': 0.0,
                'data_available': False
            }
    
    def _handle_aggregation_query(self, parsed_query: ParsedQuery, query_result: Dict[str, Any]) -> Dict[str, Any]:
        """Handle aggregation queries with table generation"""
        try:
            results = query_result.get('results', [])
            
            if not results:
                return {
                    'reply': f"Data not available: No aggregation data found for {parsed_query.metrics[0].name}. Please upload or select available datasets.",
                    'sources': [],
                    'model_version': '2.0',
                    'confidence': 0.0,
                    'data_available': False
                }
            
            # Generate table
            if parsed_query.group_by:
                # For grouped queries (e.g., "Top 5 customers by revenue")
                group_by_field = parsed_query.group_by[0].field.replace('_', ' ').title()
                metric_name = parsed_query.metrics[0].name.replace('_', ' ').title()
                headers = ['Rank', group_by_field, f'{metric_name} (ZAR)']
                title = f"Top {min(10, len(results))} {group_by_field} by {metric_name}"
            else:
                # For simple aggregation queries
                headers = ['Rank', parsed_query.metrics[0].name.replace('_', ' ').title(), 'Value (ZAR)']
                title = f"Top {min(10, len(results))} {parsed_query.metrics[0].name.replace('_', ' ').title()}"
            
            table_data = []
            
            for i, result in enumerate(results[:10], 1):  # Top 10
                row = [i]
                # Add group by fields
                for field in parsed_query.group_by:
                    row.append(result.get(field.field, 'N/A'))
                row.append(f"{result['value']:,.2f}")
                table_data.append(row)
            
            table_config = TableConfig(
                title=title,
                headers=headers,
                data=table_data
            )
            
            table_result = self.visualization_engine.generate_table(table_config)
            
            # Format response
            metric_name = parsed_query.metrics[0].name.replace('_', ' ').title()
            reply = f"Top {len(table_data)} results for {metric_name}: "
            if results:
                top_result = results[0]
                reply += f"Highest: ZAR {top_result['value']:,.2f}"
            
            return {
                'reply': reply,
                'sources': [f"Aggregation data for {metric_name}"],
                'model_version': '2.0',
                'confidence': parsed_query.confidence,
                'tables': [table_result] if table_result['success'] else [],
                'data_available': True
            }
            
        except Exception as e:
            logger.error(f"Error handling aggregation query: {e}")
            return {
                'reply': f"Data not available: {str(e)}. Please upload or select available datasets.",
                'sources': [],
                'model_version': '2.0',
                'confidence': 0.0,
                'data_available': False
            }
    
    def _handle_standard_query(self, parsed_query: ParsedQuery, query_result: Dict[str, Any]) -> Dict[str, Any]:
        """Handle standard queries (KPI lookup, filter, etc.)"""
        try:
            metric_name = parsed_query.metrics[0].name.replace('_', ' ').title()
            value = query_result.get('value', 0)
            unit = query_result.get('unit', 'ZAR')
            
            reply = f"The {metric_name} is {unit} {value:,.2f}."
            
            return {
                'reply': reply,
                'sources': [f"KPI data for {metric_name}"],
                'model_version': '2.0',
                'confidence': parsed_query.confidence,
                'data_available': True
            }
            
        except Exception as e:
            logger.error(f"Error handling standard query: {e}")
            return {
                'reply': f"Data not available: {str(e)}. Please upload or select available datasets.",
                'sources': [],
                'model_version': '2.0',
                'confidence': 0.0,
                'data_available': False
            }
    
    def _process_report_section(self, sub_query: Dict[str, Any]) -> Dict[str, Any]:
        """Process a report section from sub-query"""
        section_type = sub_query.get('section', 'text')
        query_data = sub_query.get('query', {})
        
        if section_type == 'executive_summary':
            return {
                'type': 'kpi',
                'title': 'Executive Summary',
                'kpi_data': {
                    query_data.get('metric', 'value'): query_data.get('value', 0)
                }
            }
        elif section_type == 'kpi_summary':
            return {
                'type': 'kpi',
                'title': f"KPI: {sub_query.get('kpi', 'Unknown')}",
                'kpi_data': {
                    sub_query.get('kpi', 'value'): query_data.get('value', 0)
                }
            }
        elif section_type == 'trend_analysis':
            return {
                'type': 'chart',
                'title': 'Trend Analysis',
                'chart_config': {
                    'chart_type': 'line',
                    'title': f"{query_data.get('metric', 'Metric')} Trend",
                    'x_axis': 'date',
                    'y_axis': 'value',
                    'data': query_data.get('data_points', [])
                }
            }
        else:
            return {
                'type': 'text',
                'title': section_type.replace('_', ' ').title(),
                'content': f"Section data: {query_data}"
            }
    
    def _is_query_relevant_to_bi_data(self, message: str) -> bool:
        """Check if the query is relevant to our BI data"""
        message_lower = message.lower()
        
        # Define irrelevant topics that should be rejected
        irrelevant_patterns = [
            # Weather and general information
            r'\b(weather|temperature|rain|sunny|cloudy|forecast)\b',
            r'\b(what.*weather|how.*weather|is.*raining|is.*sunny)\b',
            
            # Political and government questions - Enhanced patterns
            r'\b(who.*is|what.*is|when.*was|where.*is)\b.*\b(president|prime minister|minister|governor|mayor|leader)\b',
            r'\b(who.*is|what.*is)\b.*\b(of|from)\b.*\b(south africa|usa|america|united states|china|russia|uk|britain|france|germany|india|brazil|australia|canada|mexico|japan|korea|italy|spain|portugal)\b',
            r'\b(president|prime minister|minister|governor|mayor|leader)\b.*\b(of|from)\b.*\b(south africa|usa|america|united states|china|russia|uk|britain|france|germany|india|brazil|australia|canada|mexico|japan|korea|italy|spain|portugal)\b',
            
            # General knowledge questions - political figures and historical figures
            r'\b(who.*is|what.*is|when.*was|where.*is)\b.*\b(mandela|einstein|shakespeare|nelson|albert|william|jacob|zuma|trump|biden|obama|putin|xi|jinping|churchill|napoleon|lincoln|washington|gandhi|mother teresa|marx|darwin|newton|galileo|da vinci|michelangelo|mozart|beethoven|picasso|van gogh|paris|london|tokyo|berlin|madrid|rome|moscow|beijing|delhi|cairo|sydney|toronto|mexico city|rio|buenos aires|capitals?|capital city)\b',
            r'\b(tell.*me.*about|explain|define)\b.*\b(mandela|einstein|history|politics|science|art|music|shakespeare|president|jacob|zuma|trump|biden|obama|putin|xi|jinping|government|election|democracy|monarchy|dictatorship|physics|mathematics|biology|chemistry|astronomy|geography|literature|philosophy|psychology|sociology|anthropology|archaeology|economics|political science|international relations)\b',
            r'\b(about|information.*about)\b.*\b(einstein|mandela|shakespeare|president|history|politics|science|art|music|jacob|zuma|trump|biden|obama|putin|xi|jinping|government|election|democracy|monarchy|dictatorship|physics|mathematics|biology|chemistry|astronomy|geography|literature|philosophy|psychology|sociology|anthropology|archaeology|economics|political science|international relations)\b',
            
            # Specific political figures and leaders
            r'\b(jacob.*zuma|nelson.*mandela|donald.*trump|joe.*biden|barack.*obama|vladimir.*putin|xi.*jinping|cyril.*ramaphosa|thabo.*mbeki|fw.*de.*klerk|winston.*churchill|napoleon.*bonaparte|abraham.*lincoln|george.*washington|mahatma.*gandhi|mother.*teresa)\b',
            
            # General knowledge patterns - broad categories
            r'\b(who.*is|what.*is)\b.*\b(politician|leader|president|minister|governor|mayor|ceo|celebrity|actor|singer|artist|writer|scientist|inventor|explorer|philosopher|historian|author|composer|painter|sculptor|architect|mathematician|physicist|chemist|biologist|astronomer|geologist|psychologist|sociologist|economist|philosopher|theologian|religious leader|spiritual leader)\b',
            
            # Personal names and people queries - catch specific name patterns but avoid business terms
            r'\b(who.*is|what.*is)\b\s+(?!our|the|your|my|this|that|revenue|profit|sales|cost|expense|budget|kpi|metric|performance|growth|trend|analysis|report|customer|client|project|product|service|company|business|financial|money|zar|currency|price|value|worth|data|numbers|chart|graph|dashboard|quarter|month|year|week|daily|monthly|quarterly|annual|last|this|next|previous|current|period)[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            r'\b(tell.*me.*about|explain|define)\b\s+(?!our|the|your|my|this|that|revenue|profit|sales|cost|expense|budget|kpi|metric|performance|growth|trend|analysis|report|customer|client|project|product|service|company|business|financial|money|zar|currency|price|value|worth|data|numbers|chart|graph|dashboard|quarter|month|year|week|daily|monthly|quarterly|annual|last|this|next|previous|current|period)[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            r'\b(about|information.*about)\b\s+(?!our|the|your|my|this|that|revenue|profit|sales|cost|expense|budget|kpi|metric|performance|growth|trend|analysis|report|customer|client|project|product|service|company|business|financial|money|zar|currency|price|value|worth|data|numbers|chart|graph|dashboard|quarter|month|year|week|daily|monthly|quarterly|annual|last|this|next|previous|current|period)[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            
            # General "who is [name]" pattern - catch any capitalized name
            r'\bwho\s+is\s+[a-z]+(?:\s+[a-z]+)*\b',
            r'\bwhat\s+is\s+[a-z]+(?:\s+[a-z]+)*\b',
            
            # General knowledge questions that should be rejected
            r'\bwhat\s+is\s+(the\s+)?(meaning|purpose|reason|definition|explanation|answer)\b',
            r'\bwhat\s+is\s+(the\s+)?(best|worst|good|bad|right|wrong|correct|incorrect)\b',
            r'\bwhat\s+is\s+(the\s+)?(2\s*\+\s*2|math|mathematics|calculation|formula)\b',
            r'\bhow\s+do\s+i\s+(lose|gain|get|find|learn|know|understand|remember|forget)\b',
            r'\bhow\s+do\s+i\s+(get|go|travel|drive|walk|fly)\s+(to|from)\b',
            r'\bexplain\s+(to\s+me\s+)?[a-z]+(?:\s+[a-z]+)*\b',
            
            # Additional patterns for common irrelevant queries
            r'\bwhat\s+(music|song|band|artist|album)\s+(should|can|do)\s+i\b',
            r'\bwhat\s+(movie|film|show|series|tv|television)\s+(should|can|do)\s+i\b',
            r'\bwhat\s+(book|novel|story|author)\s+(should|can|do)\s+i\b',
            r'\bwhat\s+(food|meal|recipe|dish)\s+(should|can|do)\s+i\b',
            r'\bwhat\s+(game|sport|activity|hobby)\s+(should|can|do)\s+i\b',
            
            # Comprehensive "How do I..." patterns for irrelevant queries
            r'\bhow\s+do\s+i\s+(code|program|hack|build|make|create|develop|design|learn|study|write|read|speak|talk|walk|run|drive|fly|cook|bake|grill|eat|drink|sleep|wake|work|exercise|train|practice|play|game|dance|sing|paint|draw|photograph|travel|visit|go|come|get|find|buy|sell|trade|invest|save|spend|earn|lose|gain|quit|stop|start|begin|end|finish|complete|fix|repair|solve|understand|remember|forget|think|feel|love|hate|like|dislike|want|need|should|must|can|could|would|will|shall)\b',
            
            # Comprehensive "What should I..." patterns
            r'\bwhat\s+should\s+i\s+(do|buy|eat|drink|wear|read|watch|listen|play|learn|study|practice|work|exercise|sleep|wake|go|visit|travel|invest|save|spend|earn|choose|pick|select|decide|think|feel|say|tell|ask|know|understand|remember|forget|believe|trust|love|hate|like|dislike|want|need|try|use|make|create|build|design|write|speak|talk|walk|run|drive|fly|cook|bake|grill|fix|repair|solve|quit|stop|start|begin|end|finish|complete)\b',
            
            # "What is the best..." patterns for non-business contexts
            r'\bwhat\s+is\s+the\s+best\s+(movie|film|show|series|tv|television|music|song|band|artist|album|book|novel|story|author|game|sport|activity|hobby|food|meal|recipe|dish|restaurant|cafe|place|location|country|city|destination|vacation|holiday|product|brand|phone|laptop|computer|camera|headphone|watch|car|vehicle|advice|tip|suggestion|recommendation|way|method|approach|technique|strategy|solution|answer|choice|option|alternative)\b',
            
            # "Who was/is..." patterns for historical and current figures
            r'\bwho\s+(was|is)\s+(shakespeare|einstein|mandela|lincoln|washington|churchill|napoleon|hitler|stalin|mao|gandhi|mother teresa|darwin|newton|galileo|da vinci|michelangelo|mozart|beethoven|picasso|van gogh|ceo|president|prime minister|minister|governor|mayor|leader|king|queen|emperor|empress|pope|bishop|priest|rabbi|imam|guru|teacher|professor|doctor|scientist|inventor|artist|writer|author|composer|musician|singer|actor|actress|director|producer|politician|businessman|entrepreneur|philosopher|historian|economist|psychologist|sociologist|anthropologist|archaeologist|geologist|astronomer|physicist|chemist|biologist|mathematician)\b',
            
            # General "what is" questions for non-business topics
            r'\bwhat\s+is\s+(42|the answer to everything|the matrix|the secret|the truth|the meaning of life|love|hate|fear|hope|faith|belief|wisdom|knowledge|intelligence|creativity|imagination|inspiration|motivation|passion|emotion|feeling|mood|personality|character|behavior|habit|routine|tradition|custom|culture|society|community|family|friendship|relationship|marriage|divorce|birth|death|life|time|space|universe|earth|nature|environment|climate|weather|season|day|night|morning|afternoon|evening|weekend|vacation|holiday|festival|celebration|party|event|occasion|moment|memory|dream|nightmare|fantasy|reality|fiction|non-fiction|story|tale|myth|legend|fable|joke|humor|comedy|tragedy|drama|action|romance|horror|thriller|mystery|adventure|science fiction|fantasy|documentary|news|information|data|fact|opinion|belief|theory|hypothesis|concept|idea|thought|mind|brain|heart|soul|spirit|body|health|fitness|exercise|diet|nutrition|medicine|drug|vaccine|treatment|therapy|cure|disease|illness|symptom|pain|suffering|happiness|sadness|anger|joy|pleasure|satisfaction|disappointment|surprise|shock|confusion|curiosity|wonder|amazement|admiration|respect|honor|pride|shame|guilt|regret|forgiveness|mercy|compassion|empathy|sympathy|kindness|cruelty|violence|peace|war|conflict|struggle|challenge|obstacle|problem|difficulty|ease|comfort|security|safety|danger|risk|opportunity|chance|luck|fortune|destiny|fate|choice|decision|freedom|liberty|justice|injustice|fairness|equality|inequality|discrimination|prejudice|bias|stereotype|racism|sexism|ageism|homophobia|xenophobia|nationalism|patriotism|loyalty|betrayal|trust|distrust|honesty|dishonesty|truth|lie|fact|fiction|reality|illusion|dream|nightmare|fantasy|imagination|creativity|art|beauty|ugliness|perfection|imperfection|flaw|mistake|error|success|failure|victory|defeat|win|lose|gain|lose|profit|loss|benefit|cost|price|value|worth|quality|quantity|amount|number|size|length|width|height|depth|weight|speed|time|distance|direction|position|location|place|space|room|house|home|building|structure|bridge|road|street|path|way|route|journey|trip|travel|vacation|holiday|festival|celebration|party|event|occasion|moment|memory|dream|nightmare|fantasy|reality)\b',
            
            # Additional specific patterns for remaining problematic queries
            r'\bwhat\s+(tv|television|show|series)\s+(are|is)\s+(popular|good|best|great)\b',
            r'\bwhat\s+(diet|exercise|vitamin|cuisine)\s+(should|can|do)\s+i\b',
            r'\bwhat\s+is\s+the\s+stock\s+market\s+doing\b',
            r'\bwhat\s+can\s+you\s+do\b',
            r'\bhow\s+do\s+i\s+date\b',
            r'\bwhat\s+is\s+the\s+best\s+(product|laptop|phone|camera|watch|car)\b',
            r'\bwho\s+is\s+the\s+(current|present)\s+(president|prime minister|ceo|leader)\b',
            
            # Personal questions
            r'\b(how.*are.*you|what.*are.*you|who.*are.*you|what.*is.*your.*name)\b',
            r'\b(hello|hi|hey|good morning|good afternoon|good evening)\b',
            
            # General conversation and time
            r'\b(how.*old|what.*time|what.*date|what.*day)\b',
            r'\b(joke|funny|laugh|humor|comedy)\b',
            
            # External services and web
            r'\b(google|search|find.*on.*internet|look.*up.*online)\b',
            r'\b(email|send.*email|compose|message)\b',
            
            # Non-business topics
            r'\b(sports|football|soccer|basketball|tennis|golf|cricket|rugby|baseball|hockey|volleyball|swimming|running|cycling|boxing|wrestling|mma|ufc)\b',
            r'\b(movies|films|cinema|netflix|youtube|entertainment|music|songs|album|artist|band|concert|theater|play|drama|comedy|horror|action|romance|documentary)\b',
            r'\b(cooking|recipe|food|restaurant|travel|vacation|pasta|pizza|meal|breakfast|lunch|dinner|snack|drink|beverage|coffee|tea|wine|beer|cocktail)\b',
            r'\b(how.*to.*cook|how.*to.*make|how.*to.*prepare)\b',
            r'\b(health|medical|doctor|hospital|medicine|disease|illness|symptoms|treatment|therapy|surgery|medication|drug|vaccine|covid|coronavirus)\b',
            r'\b(education|school|university|college|student|teacher|professor|course|degree|diploma|certificate|learning|study|homework|exam|test|grade|marks)\b',
            r'\b(technology|computer|software|programming|coding|python|java|javascript|html|css|website|app|application|mobile|android|ios|windows|mac|linux)\b',
            r'\b(news|latest.*news|current.*events|headlines|breaking.*news|world.*news|local.*news|politics|election|war|conflict|peace|treaty|agreement)\b',
            r'\b(what.*happening|what.*going.*on|what.*new|what.*latest|what.*current)\b',
            
            # Science and nature (non-business)
            r'\b(space|universe|planet|star|moon|sun|earth|mars|venus|jupiter|saturn|neptune|pluto|galaxy|milky way|solar system|astronomy|astrophysics|cosmology|big bang|evolution|dinosaurs|fossils|geology|volcano|earthquake|tsunami|hurricane|tornado|climate|global warming|environment|pollution|conservation|wildlife|animals|plants|trees|forest|ocean|sea|mountain|river|lake|desert|jungle|arctic|antarctic)\b',
            
            # Entertainment and culture
            r'\b(games|gaming|video games|playstation|xbox|nintendo|pc games|mobile games|board games|card games|chess|poker|casino|gambling|lottery|betting)\b',
            r'\b(books|novels|fiction|non-fiction|poetry|poems|stories|tales|fables|myths|legends|folklore|literature|reading|library|bookstore)\b',
            r'\b(tv|television|show|series|episode|season|channel|broadcast|streaming|podcast|radio|station|frequency)\b',
            
            # Personal and social
            r'\b(relationship|dating|marriage|wedding|divorce|family|children|kids|baby|parent|mother|father|sister|brother|grandmother|grandfather|friend|friendship|love|romance|dating|single|married|engaged)\b',
            r'\b(personality|character|behavior|psychology|emotions|feelings|mood|happiness|sadness|anger|fear|anxiety|stress|depression|therapy|counseling|mental health)\b',
            
            # Hobbies and interests
            r'\b(hobby|hobbies|interest|interests|passion|leisure|free time|weekend|vacation|holiday|travel|tourism|sightseeing|photography|camera|painting|drawing|sketching|sculpting|pottery|gardening|fishing|hunting|camping|hiking|climbing|skiing|snowboarding|surfing|diving|sailing|boating|flying|piloting|driving|racing|cars|motorcycles|bicycles|motorcycles|collecting|stamps|coins|antiques|jewelry|watches)\b',
        ]
        
        # Define relevant business terms that indicate BI relevance
        # Note: Be specific to avoid false positives with general words
        relevant_terms = [
            # Financial terms (specific business context)
            'revenue', 'profit', 'income', 'sales', 'earnings', 'cost', 'expense', 'budget',
            'financial', 'money', 'zar', 'currency', 'price', 'value', 'worth',
            
            # Business metrics (specific business context)
            'kpi', 'metric', 'performance', 'growth', 'trend', 'analysis', 'report',
            'dashboard', 'chart', 'graph', 'data', 'statistics', 'numbers',
            'market', 'share', 'market share', 'market share',
            
            # Business entities (specific business context)
            'customer', 'client', 'project', 'product', 'service', 'company', 'business',
            'department', 'employee', 'staff', 'management',
            
            # Time periods (business context)
            'quarter', 'month', 'year', 'week', 'daily', 'monthly', 'quarterly', 'annual',
            'last', 'this', 'next', 'previous', 'current', 'period',
            
            # Business operations (specific business context)
            'compare', 'versus', 'vs', 'against', 'difference', 'change',
            'increase', 'decrease', 'up', 'down', 'rise', 'fall', 'growth', 'decline',
            
            # Data analysis (business context)
            'show', 'display', 'find', 'search', 'filter', 'sort', 'group',
            'total', 'sum', 'average', 'maximum', 'minimum', 'top', 'bottom'
        ]
        
        # Check if the message contains any relevant business terms FIRST
        has_business_terms = any(term in message_lower for term in relevant_terms)
        
        # If it has business terms, it's relevant regardless of other patterns
        if has_business_terms:
            return True
        
        # Check for irrelevant patterns only if no business terms found
        for pattern in irrelevant_patterns:
            if re.search(pattern, message_lower):
                return False
        
        # If no relevant terms found, check if it's a very short message (likely irrelevant)
        if len(message.strip()) < 10:
            return False
        
        # Default to relevant for longer messages that don't match irrelevant patterns
        return True

    def _log_enhanced_audit_entry(self, user_id: str, session_id: str, user_role: str,
                                query_text: str, parsed_query: ParsedQuery,
                                response_data: Dict[str, Any], processing_time: float,
                                ip_address: str, user_agent: str):
        """Log enhanced audit entry with NLQ details"""
        try:
            with transaction.atomic():
                ChatAudit.objects.create(
                    user_id=user_id,
                    user_role=user_role,
                    session_id=session_id,
                    query_text=query_text,
                    response_text=response_data.get('reply', ''),
                    detected_intent=parsed_query.query_type.value,
                    model_version=response_data.get('model_version', '2.0'),
                    confidence=parsed_query.confidence,
                    data_sources=response_data.get('sources', []),
                    processing_time=processing_time,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    # Enhanced fields
                    api_calls=[{
                        'nlq_parser': 'parsed',
                        'query_builder': 'executed',
                        'visualization_engine': 'used' if response_data.get('visualizations') else 'not_used'
                    }]
                )
        except Exception as e:
            logger.error(f"Error logging enhanced audit entry: {e}")
    
    def _handle_kpi_lookup(self, message: str) -> Dict[str, Any]:
        """Handle KPI lookup queries"""
        # Extract KPI name and period from message
        kpi_name = self._extract_kpi_name(message)
        period = self._extract_period(message)
        
        if not kpi_name:
            return {
                'reply': "I don't have that data. Please specify which KPI you'd like to know about (e.g., net profit, revenue, sales).",
                'sources': [],
                'model_version': '1.0',
                'confidence': 0.0
            }
        
        # Get KPI data
        data = self.data_manager.get_kpi_data(kpi_name, period)
        
        # Generate response
        reply = self.response_generator.format_kpi_response(data, kpi_name, period or 'current period')
        
        return {
            'reply': reply,
            'sources': [data['source']] if data.get('success') else [],
            'model_version': '1.0',
            'confidence': 0.9 if data.get('success') else 0.0
        }
    
    def _handle_forecast(self, message: str) -> Dict[str, Any]:
        """Handle forecasting queries"""
        # Extract forecast parameters
        horizon = self._extract_forecast_horizon(message)
        region = self._extract_region(message)
        
        # Get forecast data
        data = self.data_manager.get_sales_forecast(horizon, region)
        
        # Generate response
        reply = self.response_generator.format_forecast_response(data, horizon)
        
        return {
            'reply': reply,
            'sources': [data['source']] if data.get('success') else [],
            'model_version': data['data'].get('model_version', '1.0') if data.get('success') else '1.0',
            'confidence': data['data'].get('confidence', 0.8) if data.get('success') else 0.0
        }
    
    def _handle_whatif(self, message: str) -> Dict[str, Any]:
        """Handle what-if scenario queries"""
        # Extract scenario parameters
        changes = self._extract_scenario_changes(message)
        target = self._extract_target_metric(message)
        
        if not changes:
            return {
                'reply': "I don't have that data. Please specify what changes you'd like to simulate (e.g., increase labor cost by 10%).",
                'sources': [],
                'model_version': '1.0',
                'confidence': 0.0
            }
        
        # Run scenario
        data = self.data_manager.run_whatif_scenario(changes, target)
        
        # Generate response
        reply = self.response_generator.format_whatif_response(data)
        
        return {
            'reply': reply,
            'sources': [data['source']] if data.get('success') else [],
            'model_version': data['data'].get('model_version', '1.0') if data.get('success') else '1.0',
            'confidence': data['data'].get('confidence', 0.8) if data.get('success') else 0.0
        }
    
    def _handle_anomaly_explain(self, message: str) -> Dict[str, Any]:
        """Handle anomaly explanation queries"""
        # Get anomalies
        data = self.data_manager.get_anomalies()
        
        # Generate response
        reply = self.response_generator.format_anomaly_response(data)
        
        return {
            'reply': reply,
            'sources': [data['source']] if data.get('success') else [],
            'model_version': '1.0',
            'confidence': 0.8 if data.get('success') else 0.0
        }
    
    def _handle_data_upload(self, message: str) -> Dict[str, Any]:
        """Handle data upload queries"""
        return {
            'reply': "To upload data, please use the Data Ingestion section in the dashboard. I can help you analyze the data once it's uploaded.",
            'sources': [],
            'model_version': '1.0',
            'confidence': 0.9
        }
    
    def _handle_help(self, message: str) -> Dict[str, Any]:
        """Handle help queries"""
        help_text = """
I can help you with:
• KPI queries: "What is our net profit for March 2024?"
• Sales forecasts: "What is the 3-month sales forecast?"
• What-if scenarios: "What if we increase labor cost by 10%?"
• Anomaly explanations: "Explain the recent cost anomalies"
• Data uploads: "How do I upload new data?"

I only use actual data from your system and never make up information.
        """.strip()
        
        return {
            'reply': help_text,
            'sources': [],
            'model_version': '1.0',
            'confidence': 0.9
        }
    
    def _handle_general(self, message: str) -> Dict[str, Any]:
        """Handle general queries"""
        return {
            'reply': "I don't have that data. Please ask me about KPIs, forecasts, scenarios, or anomalies using your actual business data.",
            'sources': [],
            'model_version': '1.0',
            'confidence': 0.0
        }
    
    def _extract_kpi_name(self, message: str) -> Optional[str]:
        """Extract KPI name from message"""
        kpi_patterns = {
            'net profit': 'Net_Profit',
            'revenue': 'Revenue',
            'sales': 'Sales',
            'cost': 'Cost',
            'expense': 'Expense',
            'profit': 'Net_Profit'
        }
        
        message_lower = message.lower()
        for pattern, kpi in kpi_patterns.items():
            if pattern in message_lower:
                return kpi
        return None
    
    def _extract_period(self, message: str) -> Optional[str]:
        """Extract time period from message"""
        # Simple period extraction - can be enhanced
        if 'march 2024' in message.lower():
            return '2024-03'
        elif 'april 2024' in message.lower():
            return '2024-04'
        # Add more period patterns as needed
        return None
    
    def _extract_forecast_horizon(self, message: str) -> int:
        """Extract forecast horizon from message with enhanced NLP"""
        message_lower = message.lower()
        
        # Specific time periods
        if any(period in message_lower for period in ['3 month', 'three month', 'quarter']):
            return 3
        elif any(period in message_lower for period in ['6 month', 'six month', 'half year']):
            return 6
        elif any(period in message_lower for period in ['12 month', 'twelve month', 'year', 'annual']):
            return 12
        elif any(period in message_lower for period in ['1 month', 'one month', 'monthly']):
            return 1
        elif any(period in message_lower for period in ['2 month', 'two month']):
            return 2
        
        # Natural language indicators
        if any(word in message_lower for word in ['recent', 'latest', 'current', 'short term']):
            return 3  # Default to 3 months for recent forecasts
        elif any(word in message_lower for word in ['long term', 'future', 'upcoming']):
            return 12  # Default to 12 months for long-term forecasts
        
        return 3  # Default to 3 months
    
    def _extract_region(self, message: str) -> Optional[str]:
        """Extract region from message"""
        regions = ['north', 'south', 'east', 'west']
        message_lower = message.lower()
        for region in regions:
            if region in message_lower:
                return region.title()
        return None
    
    def _extract_scenario_changes(self, message: str) -> Dict[str, float]:
        """Extract scenario changes from message"""
        changes = {}
        
        # Extract percentage changes
        patterns = [
            (r'increase.*labor.*(\d+)%', 'Labor_Expense_pct'),
            (r'decrease.*labor.*(\d+)%', 'Labor_Expense_pct'),
            (r'increase.*cost.*(\d+)%', 'Cost_pct'),
            (r'decrease.*cost.*(\d+)%', 'Cost_pct'),
        ]
        
        for pattern, key in patterns:
            match = re.search(pattern, message.lower())
            if match:
                value = float(match.group(1))
                if 'decrease' in pattern:
                    value = -value
                changes[key] = value
        
        return changes
    
    def _extract_target_metric(self, message: str) -> str:
        """Extract target metric from message"""
        if 'profit' in message.lower():
            return 'Net_Profit'
        elif 'revenue' in message.lower():
            return 'Revenue'
        return 'Net_Profit'  # Default
    
    def _log_audit_entry(self, **kwargs):
        """Log audit entry to database"""
        try:
            with transaction.atomic():
                ChatAudit.objects.create(**kwargs)
        except Exception as e:
            logger.error(f"Error logging audit entry: {e}")
