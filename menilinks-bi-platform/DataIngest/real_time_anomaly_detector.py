"""
Real-Time Anomaly Detection ML Algorithm for Menilinks BI Platform

This module provides real-time anomaly detection that works simultaneously with the data ingestion process,
providing immediate feedback on anomalies as files are being uploaded and processed.

Author: ML Engineer
Date: 2024
"""

import pandas as pd
import numpy as np
import logging
import json
import joblib
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Union, Any, Callable
from pathlib import Path
import warnings
import os
import sys
import django
warnings.filterwarnings('ignore')

# Django Setup for backend integration
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

# Django imports
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from data_ingestion.models import DataUpload, DataValidationRule, DataSource

# ML Libraries
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler, LabelEncoder, RobustScaler
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from sklearn.metrics import precision_score, recall_score, f1_score, classification_report
from sklearn.feature_selection import SelectKBest, f_regression, mutual_info_regression
from sklearn.decomposition import PCA
import category_encoders as ce

# Advanced ML libraries
from scipy import stats
from scipy.spatial.distance import mahalanobis
import statsmodels.api as sm
from statsmodels.tsa.seasonal import seasonal_decompose

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('real_time_anomaly_detection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class RealTimeAnomalyDetector:
    """
    Real-time anomaly detection system that works simultaneously with data ingestion
    """
    
    def __init__(self, model_path: str = 'real_time_anomaly_models.joblib'):
        self.model_path = model_path
        self.models = {}
        self.scalers = {}
        self.label_encoders = {}
        self.feature_columns = {}
        self.anomaly_thresholds = {}
        self.detection_history = []
        self.real_time_stats = {}
        
        # Business rules for different data types
        self.business_rules = {
            'sales': {
                'quantity_tonnes': {'min': 0, 'max': 10000, 'critical': True},
                'sale_price_zar_per_tonne': {'min': 100, 'max': 50000, 'critical': True},
                'revenue_zar': {'min': 0, 'max': 500000000, 'critical': True},
                'date_consistency': {'check_future_dates': True, 'critical': False},
                'customer_consistency': {'check_known_customers': True, 'critical': False}
            },
            'expenses': {
                'amount_zar': {'min': 0, 'max': 1000000, 'critical': True},
                'negative_amounts': {'allowed': False, 'critical': True},
                'date_consistency': {'check_future_dates': True, 'critical': False},
                'category_consistency': {'check_valid_categories': True, 'critical': False}
            },
            'projects': {
                'duration_days': {'min': 1, 'max': 365, 'critical': True},
                'load_count': {'min': 1, 'max': 100, 'critical': True},
                'estimated_cost_zar': {'min': 0, 'max': 1000000, 'critical': True},
                'actual_cost_zar': {'min': 0, 'max': 1000000, 'critical': True},
                'cost_variance': {'max_percentage': 50, 'critical': True},
                'date_consistency': {'check_future_dates': True, 'critical': False}
            }
        }
        
        # Load pre-trained models if available
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models from disk"""
        try:
            if os.path.exists(self.model_path):
                saved_data = joblib.load(self.model_path)
                self.models = saved_data.get('models', {})
                self.scalers = saved_data.get('scalers', {})
                self.label_encoders = saved_data.get('label_encoders', {})
                self.feature_columns = saved_data.get('feature_columns', {})
                self.anomaly_thresholds = saved_data.get('anomaly_thresholds', {})
                logger.info(f"Loaded {len(self.models)} pre-trained models")
        except Exception as e:
            logger.warning(f"Could not load pre-trained models: {e}")
    
    def _save_models(self):
        """Save trained models to disk"""
        try:
            saved_data = {
                'models': self.models,
                'scalers': self.scalers,
                'label_encoders': self.label_encoders,
                'feature_columns': self.feature_columns,
                'anomaly_thresholds': self.anomaly_thresholds,
                'timestamp': datetime.now().isoformat()
            }
            joblib.dump(saved_data, self.model_path)
            logger.info(f"Saved {len(self.models)} models to {self.model_path}")
        except Exception as e:
            logger.error(f"Error saving models: {e}")
    
    def detect_anomalies_real_time(self, df: pd.DataFrame, schema: str, 
                                 file_path: str = None, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Detect anomalies in real-time as data is being ingested
        
        Args:
            df: DataFrame being processed
            schema: Data schema type (sales, expenses, projects)
            file_path: Path to the file being processed
            user_id: ID of the user uploading the file
            
        Returns:
            Real-time anomaly detection results
        """
        logger.info(f"Starting real-time anomaly detection for {schema} data")
        
        start_time = datetime.now()
        detection_results = {
            'timestamp': start_time.isoformat(),
            'file_path': file_path,
            'schema': schema,
            'user_id': user_id,
            'total_records': len(df),
            'anomalies_detected': 0,
            'critical_anomalies': 0,
            'anomaly_details': [],
            'detection_methods_used': [],
            'processing_time': 0,
            'recommendations': [],
            'risk_score': 0.0
        }
        
        try:
            # 1. Statistical Anomaly Detection
            stat_anomalies = self._statistical_anomaly_detection(df, schema)
            detection_results['anomaly_details'].extend(stat_anomalies)
            detection_results['detection_methods_used'].append('statistical')
            
            # 2. Business Rules Validation
            business_anomalies = self._business_rules_detection(df, schema)
            detection_results['anomaly_details'].extend(business_anomalies)
            detection_results['detection_methods_used'].append('business_rules')
            
            # 3. ML-based Anomaly Detection
            if len(df) > 10:  # Only use ML methods for sufficient data
                ml_anomalies = self._ml_based_anomaly_detection(df, schema)
                detection_results['anomaly_details'].extend(ml_anomalies)
                detection_results['detection_methods_used'].append('ml_based')
            
            # 4. Temporal Anomaly Detection (if date columns exist)
            if any('date' in col.lower() for col in df.columns):
                temporal_anomalies = self._temporal_anomaly_detection(df, schema)
                detection_results['anomaly_details'].extend(temporal_anomalies)
                detection_results['detection_methods_used'].append('temporal')
            
            # 5. Calculate summary statistics
            detection_results['anomalies_detected'] = len(detection_results['anomaly_details'])
            detection_results['critical_anomalies'] = len([
                a for a in detection_results['anomaly_details'] 
                if a.get('severity', 'low') == 'critical'
            ])
            
            # 6. Calculate risk score
            detection_results['risk_score'] = self._calculate_risk_score(detection_results)
            
            # 7. Generate recommendations
            detection_results['recommendations'] = self._generate_recommendations(detection_results)
            
            # 8. Update real-time statistics
            self._update_real_time_stats(detection_results)
            
            # 9. Store detection history
            self.detection_history.append(detection_results)
            
            # 10. Calculate processing time
            end_time = datetime.now()
            detection_results['processing_time'] = (end_time - start_time).total_seconds()
            
            logger.info(f"Real-time anomaly detection completed: {detection_results['anomalies_detected']} anomalies found")
            
            return detection_results
            
        except Exception as e:
            logger.error(f"Error in real-time anomaly detection: {e}")
            detection_results['error'] = str(e)
            return detection_results
    
    def _statistical_anomaly_detection(self, df: pd.DataFrame, schema: str) -> List[Dict[str, Any]]:
        """Statistical anomaly detection using Z-score and IQR methods"""
        anomalies = []
        
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_columns:
            if col in df.columns and df[col].notna().sum() > 0:
                # Z-score method
                z_scores = np.abs(stats.zscore(df[col].dropna()))
                z_anomalies = df[df[col].notna()][z_scores > 3]
                
                if len(z_anomalies) > 0:
                    for idx, row in z_anomalies.iterrows():
                        anomalies.append({
                            'row_index': idx,
                            'column': col,
                            'value': row[col],
                            'method': 'z_score',
                            'severity': 'high' if z_scores[z_scores > 3][0] > 5 else 'medium',
                            'description': f"Z-score anomaly in {col}: value {row[col]:.2f} (z-score: {z_scores[z_scores > 3][0]:.2f})",
                            'threshold': 3.0,
                            'actual_score': float(z_scores[z_scores > 3][0])
                        })
                
                # IQR method
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                iqr_anomalies = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                
                if len(iqr_anomalies) > 0:
                    for idx, row in iqr_anomalies.iterrows():
                        anomalies.append({
                            'row_index': idx,
                            'column': col,
                            'value': row[col],
                            'method': 'iqr',
                            'severity': 'medium',
                            'description': f"IQR anomaly in {col}: value {row[col]:.2f} (bounds: [{lower_bound:.2f}, {upper_bound:.2f}])",
                            'threshold': f"[{lower_bound:.2f}, {upper_bound:.2f}]",
                            'actual_score': float(abs(row[col] - df[col].median()) / IQR)
                        })
        
        return anomalies
    
    def _business_rules_detection(self, df: pd.DataFrame, schema: str) -> List[Dict[str, Any]]:
        """Business rules validation for different data schemas"""
        anomalies = []
        
        if schema not in self.business_rules:
            return anomalies
        
        rules = self.business_rules[schema]
        
        for rule_name, rule_config in rules.items():
            if rule_name in df.columns:
                col = rule_name
                
                # Range validation
                if 'min' in rule_config and 'max' in rule_config:
                    min_val = rule_config['min']
                    max_val = rule_config['max']
                    critical = rule_config.get('critical', False)
                    
                    range_violations = df[(df[col] < min_val) | (df[col] > max_val)]
                    
                    for idx, row in range_violations.iterrows():
                        anomalies.append({
                            'row_index': idx,
                            'column': col,
                            'value': row[col],
                            'method': 'business_rules',
                            'severity': 'critical' if critical else 'high',
                            'description': f"Business rule violation in {col}: value {row[col]:.2f} outside range [{min_val}, {max_val}]",
                            'rule': f"Range: [{min_val}, {max_val}]",
                            'critical': critical
                        })
                
                # Negative value check
                if rule_name == 'amount_zar' and not rule_config.get('allowed', True):
                    negative_values = df[df[col] < 0]
                    
                    for idx, row in negative_values.iterrows():
                        anomalies.append({
                            'row_index': idx,
                            'column': col,
                            'value': row[col],
                            'method': 'business_rules',
                            'severity': 'critical',
                            'description': f"Negative value in {col}: {row[col]:.2f}",
                            'rule': 'No negative amounts allowed',
                            'critical': True
                        })
            
            # Date consistency checks
            elif rule_name == 'date_consistency':
                date_columns = [col for col in df.columns if 'date' in col.lower()]
                
                for date_col in date_columns:
                    if date_col in df.columns:
                        # Check for future dates
                        if rule_config.get('check_future_dates', False):
                            future_dates = df[pd.to_datetime(df[date_col]) > pd.Timestamp.now()]
                            
                            for idx, row in future_dates.iterrows():
                                anomalies.append({
                                    'row_index': idx,
                                    'column': date_col,
                                    'value': row[date_col],
                                    'method': 'business_rules',
                                    'severity': 'medium',
                                    'description': f"Future date in {date_col}: {row[date_col]}",
                                    'rule': 'No future dates allowed',
                                    'critical': False
                                })
        
        return anomalies
    
    def _ml_based_anomaly_detection(self, df: pd.DataFrame, schema: str) -> List[Dict[str, Any]]:
        """ML-based anomaly detection using Isolation Forest and DBSCAN"""
        anomalies = []
        
        try:
            # Prepare features
            df_features = self._prepare_features_for_ml(df, schema)
            
            if len(df_features) == 0:
                return anomalies
            
            # Isolation Forest
            iso_forest = IsolationForest(contamination=0.1, random_state=42)
            iso_predictions = iso_forest.fit_predict(df_features)
            iso_anomalies = df[iso_predictions == -1]
            
            for idx, row in iso_anomalies.iterrows():
                anomalies.append({
                    'row_index': idx,
                    'column': 'multiple',
                    'value': 'N/A',
                    'method': 'isolation_forest',
                    'severity': 'medium',
                    'description': f"Isolation Forest detected anomaly in row {idx}",
                    'confidence': 0.8,
                    'critical': False
                })
            
            # DBSCAN for clustering anomalies
            if len(df_features) > 5:
                dbscan = DBSCAN(eps=0.5, min_samples=3)
                dbscan_predictions = dbscan.fit_predict(df_features)
                
                # Find noise points (anomalies)
                noise_points = df[dbscan_predictions == -1]
                
                for idx, row in noise_points.iterrows():
                    anomalies.append({
                        'row_index': idx,
                        'column': 'multiple',
                        'value': 'N/A',
                        'method': 'dbscan',
                        'severity': 'low',
                        'description': f"DBSCAN detected outlier in row {idx}",
                        'confidence': 0.6,
                        'critical': False
                    })
        
        except Exception as e:
            logger.warning(f"ML-based anomaly detection failed: {e}")
        
        return anomalies
    
    def _temporal_anomaly_detection(self, df: pd.DataFrame, schema: str) -> List[Dict[str, Any]]:
        """Temporal anomaly detection for time-series data"""
        anomalies = []
        
        date_columns = [col for col in df.columns if 'date' in col.lower()]
        
        for date_col in date_columns:
            if date_col in df.columns:
                try:
                    # Convert to datetime
                    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
                    
                    # Check for duplicate dates (if not expected)
                    if schema == 'sales':
                        duplicate_dates = df[df.duplicated(subset=[date_col], keep=False)]
                        
                        for idx, row in duplicate_dates.iterrows():
                            anomalies.append({
                                'row_index': idx,
                                'column': date_col,
                                'value': row[date_col],
                                'method': 'temporal',
                                'severity': 'low',
                                'description': f"Duplicate date in {date_col}: {row[date_col]}",
                                'rule': 'Duplicate dates detected',
                                'critical': False
                            })
                    
                    # Check for gaps in time series
                    if len(df) > 1:
                        df_sorted = df.sort_values(date_col)
                        date_diffs = df_sorted[date_col].diff().dropna()
                        
                        # Find unusually large gaps
                        mean_gap = date_diffs.mean()
                        std_gap = date_diffs.std()
                        
                        large_gaps = date_diffs[date_diffs > mean_gap + 2 * std_gap]
                        
                        for gap_date in large_gaps.index:
                            anomalies.append({
                                'row_index': gap_date,
                                'column': date_col,
                                'value': df.loc[gap_date, date_col],
                                'method': 'temporal',
                                'severity': 'medium',
                                'description': f"Large time gap detected: {large_gaps[gap_date].days} days",
                                'rule': f"Gap > {mean_gap.days + 2 * std_gap.days} days",
                                'critical': False
                            })
                
                except Exception as e:
                    logger.warning(f"Temporal anomaly detection failed for {date_col}: {e}")
        
        return anomalies
    
    def _prepare_features_for_ml(self, df: pd.DataFrame, schema: str) -> pd.DataFrame:
        """Prepare features for ML-based anomaly detection"""
        try:
            df_features = df.copy()
            
            # Handle missing values
            numeric_columns = df_features.select_dtypes(include=[np.number]).columns
            for col in numeric_columns:
                if df_features[col].isna().sum() > 0:
                    df_features[col] = df_features[col].fillna(df_features[col].median())
            
            # Encode categorical variables
            categorical_columns = df_features.select_dtypes(include=['object']).columns
            for col in categorical_columns:
                if col in df_features.columns:
                    le = LabelEncoder()
                    df_features[f'{col}_encoded'] = le.fit_transform(df_features[col].astype(str))
            
            # Select only numeric features
            df_features = df_features.select_dtypes(include=[np.number])
            
            # Remove columns with all zeros or constants
            df_features = df_features.loc[:, (df_features != 0).any(axis=0)]
            df_features = df_features.loc[:, df_features.std() > 0]
            
            return df_features
            
        except Exception as e:
            logger.warning(f"Feature preparation failed: {e}")
            return pd.DataFrame()
    
    def _calculate_risk_score(self, detection_results: Dict[str, Any]) -> float:
        """Calculate overall risk score based on detected anomalies"""
        risk_score = 0.0
        
        for anomaly in detection_results['anomaly_details']:
            severity = anomaly.get('severity', 'low')
            
            if severity == 'critical':
                risk_score += 10.0
            elif severity == 'high':
                risk_score += 5.0
            elif severity == 'medium':
                risk_score += 2.0
            else:
                risk_score += 0.5
        
        # Normalize by total records
        total_records = detection_results['total_records']
        if total_records > 0:
            risk_score = min(100.0, (risk_score / total_records) * 100)
        
        return round(risk_score, 2)
    
    def _generate_recommendations(self, detection_results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on detected anomalies"""
        recommendations = []
        
        anomaly_count = detection_results['anomalies_detected']
        critical_count = detection_results['critical_anomalies']
        risk_score = detection_results['risk_score']
        
        if critical_count > 0:
            recommendations.append(f"⚠️ CRITICAL: {critical_count} critical anomalies detected. Immediate review required.")
        
        if risk_score > 50:
            recommendations.append(f"🚨 HIGH RISK: Risk score {risk_score}%. Comprehensive data review recommended.")
        elif risk_score > 20:
            recommendations.append(f"⚠️ MEDIUM RISK: Risk score {risk_score}%. Review flagged records.")
        
        # Specific recommendations based on anomaly types
        anomaly_types = {}
        for anomaly in detection_results['anomaly_details']:
            method = anomaly.get('method', 'unknown')
            anomaly_types[method] = anomaly_types.get(method, 0) + 1
        
        for method, count in anomaly_types.items():
            if method == 'business_rules' and count > 0:
                recommendations.append(f"📋 Business Rules: {count} violations found. Check data quality standards.")
            elif method == 'statistical' and count > 0:
                recommendations.append(f"📊 Statistical: {count} outliers detected. Verify data accuracy.")
            elif method == 'temporal' and count > 0:
                recommendations.append(f"⏰ Temporal: {count} time-related issues. Check date consistency.")
        
        if not recommendations:
            recommendations.append("✅ Data quality appears good. Continue monitoring.")
        
        return recommendations
    
    def _update_real_time_stats(self, detection_results: Dict[str, Any]):
        """Update real-time statistics for monitoring"""
        schema = detection_results['schema']
        
        if schema not in self.real_time_stats:
            self.real_time_stats[schema] = {
                'total_files_processed': 0,
                'total_records_processed': 0,
                'total_anomalies_detected': 0,
                'total_critical_anomalies': 0,
                'average_risk_score': 0.0,
                'last_processed': None
            }
        
        stats = self.real_time_stats[schema]
        stats['total_files_processed'] += 1
        stats['total_records_processed'] += detection_results['total_records']
        stats['total_anomalies_detected'] += detection_results['anomalies_detected']
        stats['total_critical_anomalies'] += detection_results['critical_anomalies']
        stats['last_processed'] = detection_results['timestamp']
        
        # Update average risk score
        if stats['total_files_processed'] > 0:
            stats['average_risk_score'] = (
                (stats['average_risk_score'] * (stats['total_files_processed'] - 1) + 
                 detection_results['risk_score']) / stats['total_files_processed']
            )
    
    def get_real_time_stats(self, schema: Optional[str] = None) -> Dict[str, Any]:
        """Get real-time statistics for monitoring"""
        if schema:
            return self.real_time_stats.get(schema, {})
        return self.real_time_stats
    
    def get_detection_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent detection history"""
        return self.detection_history[-limit:] if self.detection_history else []
    
    def get_anomaly_summary(self, detection_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a summary of detected anomalies for display"""
        summary = {
            'overview': {
                'total_records': detection_results['total_records'],
                'anomalies_detected': detection_results['anomalies_detected'],
                'critical_anomalies': detection_results['critical_anomalies'],
                'risk_score': detection_results['risk_score'],
                'processing_time': detection_results['processing_time']
            },
            'anomalies_by_method': {},
            'anomalies_by_severity': {},
            'top_anomalies': [],
            'recommendations': detection_results['recommendations']
        }
        
        # Group anomalies by method
        for anomaly in detection_results['anomaly_details']:
            method = anomaly.get('method', 'unknown')
            severity = anomaly.get('severity', 'low')
            
            if method not in summary['anomalies_by_method']:
                summary['anomalies_by_method'][method] = 0
            summary['anomalies_by_method'][method] += 1
            
            if severity not in summary['anomalies_by_severity']:
                summary['anomalies_by_severity'][severity] = 0
            summary['anomalies_by_severity'][severity] += 1
        
        # Get top anomalies (most severe)
        critical_anomalies = [a for a in detection_results['anomaly_details'] if a.get('severity') == 'critical']
        high_anomalies = [a for a in detection_results['anomaly_details'] if a.get('severity') == 'high']
        
        summary['top_anomalies'] = (critical_anomalies + high_anomalies)[:10]
        
        return summary


# Integration with the main data ingestion system
class IntegratedAnomalyDetector:
    """
    Integrated anomaly detector that works with the main data ingestion system
    """
    
    def __init__(self):
        self.real_time_detector = RealTimeAnomalyDetector()
        self.detection_callbacks = []
    
    def add_detection_callback(self, callback: Callable):
        """Add a callback function to be called when anomalies are detected"""
        self.detection_callbacks.append(callback)
    
    def process_file_with_anomaly_detection(self, df: pd.DataFrame, schema: str, 
                                          file_path: str = None, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Process a file with integrated anomaly detection
        
        Args:
            df: DataFrame to process
            schema: Data schema type
            file_path: Path to the file
            user_id: ID of the user
            
        Returns:
            Processing results with anomaly detection
        """
        # Perform real-time anomaly detection
        anomaly_results = self.real_time_detector.detect_anomalies_real_time(
            df, schema, file_path, user_id
        )
        
        # Generate summary for display
        anomaly_summary = self.real_time_detector.get_anomaly_summary(anomaly_results)
        
        # Call detection callbacks
        for callback in self.detection_callbacks:
            try:
                callback(anomaly_results, anomaly_summary)
            except Exception as e:
                logger.error(f"Error in detection callback: {e}")
        
        return {
            'anomaly_detection': anomaly_results,
            'anomaly_summary': anomaly_summary,
            'processing_status': 'completed_with_anomalies' if anomaly_results['anomalies_detected'] > 0 else 'completed'
        }


# Utility functions for the frontend
def format_anomaly_for_display(anomaly: Dict[str, Any]) -> Dict[str, Any]:
    """Format anomaly data for frontend display"""
    severity_colors = {
        'critical': '#dc3545',  # Red
        'high': '#fd7e14',      # Orange
        'medium': '#ffc107',    # Yellow
        'low': '#17a2b8'        # Blue
    }
    
    method_icons = {
        'statistical': '📊',
        'business_rules': '📋',
        'isolation_forest': '🌲',
        'dbscan': '🔍',
        'temporal': '⏰',
        'z_score': '📈',
        'iqr': '📉'
    }
    
    return {
        'id': f"{anomaly.get('row_index', 'unknown')}_{anomaly.get('column', 'unknown')}",
        'row_index': anomaly.get('row_index', 'unknown'),
        'column': anomaly.get('column', 'unknown'),
        'value': anomaly.get('value', 'N/A'),
        'method': anomaly.get('method', 'unknown'),
        'method_icon': method_icons.get(anomaly.get('method', 'unknown'), '❓'),
        'severity': anomaly.get('severity', 'low'),
        'severity_color': severity_colors.get(anomaly.get('severity', 'low'), '#6c757d'),
        'description': anomaly.get('description', 'No description available'),
        'critical': anomaly.get('critical', False),
        'confidence': anomaly.get('confidence', 0.0),
        'timestamp': datetime.now().isoformat()
    }


def create_anomaly_report(anomaly_results: Dict[str, Any]) -> Dict[str, Any]:
    """Create a comprehensive anomaly report for the frontend"""
    return {
        'report_id': f"anomaly_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        'timestamp': datetime.now().isoformat(),
        'file_info': {
            'path': anomaly_results.get('file_path', 'Unknown'),
            'schema': anomaly_results.get('schema', 'Unknown'),
            'total_records': anomaly_results.get('total_records', 0)
        },
        'anomaly_summary': {
            'total_anomalies': anomaly_results.get('anomalies_detected', 0),
            'critical_anomalies': anomaly_results.get('critical_anomalies', 0),
            'risk_score': anomaly_results.get('risk_score', 0.0),
            'processing_time': anomaly_results.get('processing_time', 0.0)
        },
        'anomalies': [
            format_anomaly_for_display(anomaly) 
            for anomaly in anomaly_results.get('anomaly_details', [])
        ],
        'recommendations': anomaly_results.get('recommendations', []),
        'detection_methods': anomaly_results.get('detection_methods_used', [])
    }


if __name__ == "__main__":
    # Example usage
    detector = RealTimeAnomalyDetector()
    
    # Create sample data
    sample_data = pd.DataFrame({
        'amount': [100, 200, 300, 50000, 400],  # 50000 is an anomaly
        'date': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05'],
        'category': ['A', 'B', 'A', 'C', 'B']
    })
    
    # Detect anomalies
    results = detector.detect_anomalies_real_time(sample_data, 'expenses', 'test_file.csv')
    
    print("Anomaly Detection Results:")
    print(json.dumps(results, indent=2))
    
    # Create report
    report = create_anomaly_report(results)
    print("\nAnomaly Report:")
    print(json.dumps(report, indent=2))
