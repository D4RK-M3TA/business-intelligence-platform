"""
Menilinks Mining BI - Enhanced Data Ingestion and Validation Module

This module provides comprehensive data ingestion, validation, categorization, and anomaly detection
for CSV and PDF files, with automatic categorization into sales, expenses, and project categories.
Integrates with Django backend for seamless data processing.

Author: ML Engineer
Date: 2024
"""

import pandas as pd
import numpy as np
import logging
import json
import joblib
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Union, Any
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

# Django imports for backend integration
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from data_ingestion.models import DataUpload, DataValidationRule, DataSource
from sales.models import Sale, Order, Invoice, Quotation, Opportunity
from projects.models import Project, Task, Expense as ProjectExpense
from customers.models import Customer

# ML Libraries
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from sklearn.metrics import precision_score, recall_score, f1_score, classification_report
from sklearn.feature_selection import SelectKBest, f_regression
import category_encoders as ce

# PDF Processing
import PyPDF2
import io
import re
from pdfplumber import open as pdf_open

# Real-time Anomaly Detection
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import RobustScaler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('menilinks_validation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Schema definitions for different data types
SCHEMAS = {
    'sales': {
        'required_columns': ['Sale_ID', 'Sale_Date', 'Customer', 'Region', 'Material_Status', 
                           'Quantity_tonnes', 'Sale_Price_ZAR_per_tonne', 'Revenue_ZAR'],
        'column_types': {
            'Sale_ID': 'object',
            'Sale_Date': 'datetime64[ns]',
            'Customer': 'object',
            'Region': 'object',
            'Material_Status': 'object',
            'Quantity_tonnes': 'float64',
            'Sale_Price_ZAR_per_tonne': 'float64',
            'Revenue_ZAR': 'float64'
        },
        'validation_rules': {
            'Quantity_tonnes': {'min': 0, 'max': 10000},
            'Sale_Price_ZAR_per_tonne': {'min': 100, 'max': 50000},
            'Revenue_ZAR': {'min': 0, 'max': 500000000}
        },
        'django_model': 'Sale',
        'file_patterns': ['*sales*', '*invoice*', '*revenue*', '*customer*']
    },
    'expenses': {
        'required_columns': ['Expense_ID', 'Expense_Date', 'Category', 'Amount_ZAR', 'Related_Sale_ID', 'Notes'],
        'column_types': {
            'Expense_ID': 'object',
            'Expense_Date': 'datetime64[ns]',
            'Category': 'object',
            'Amount_ZAR': 'float64',
            'Related_Sale_ID': 'object',
            'Notes': 'object'
        },
        'validation_rules': {
            'Amount_ZAR': {'min': 0, 'max': 1000000}
        },
        'django_model': 'Expense',
        'file_patterns': ['*expense*', '*cost*', '*payment*', '*bill*']
    },
    'projects': {
        'required_columns': ['Project_ID', 'Task_Type', 'Load_Count', 'Material_Status', 'Start_Date', 
                           'End_Date', 'Duration_Days', 'Estimated_Cost_ZAR', 'Actual_Cost_ZAR'],
        'column_types': {
            'Project_ID': 'object',
            'Task_Type': 'object',
            'Load_Count': 'int64',
            'Material_Status': 'object',
            'Start_Date': 'datetime64[ns]',
            'End_Date': 'datetime64[ns]',
            'Duration_Days': 'int64',
            'Estimated_Cost_ZAR': 'float64',
            'Actual_Cost_ZAR': 'float64'
        },
        'validation_rules': {
            'Load_Count': {'min': 1, 'max': 100},
            'Duration_Days': {'min': 1, 'max': 365},
            'Estimated_Cost_ZAR': {'min': 0, 'max': 1000000},
            'Actual_Cost_ZAR': {'min': 0, 'max': 1000000}
        },
        'django_model': 'Project',
        'file_patterns': ['*project*', '*task*', '*load*', '*crush*', '*wash*']
    }
}

# File categorization patterns
FILE_CATEGORIZATION = {
    'sales_keywords': ['sale', 'invoice', 'revenue', 'customer', 'order', 'quotation', 'opportunity'],
    'expenses_keywords': ['expense', 'cost', 'payment', 'bill', 'labor', 'maintenance', 'utilities', 'chemicals', 'admin'],
    'projects_keywords': ['project', 'task', 'load', 'crush', 'wash', 'weigh', 'quality', 'transport', 'duration']
}

# PDF extraction patterns for invoices
INVOICE_PATTERNS = {
    'invoice_number': r'(?:invoice|inv|bill)\s*#?\s*([A-Z0-9\-]+)',
    'amount': r'(?:total|amount|sum|due)\s*:?\s*R?\s*([\d,]+\.?\d*)',
    'date': r'(?:date|issued|created)\s*:?\s*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})',
    'customer': r'(?:customer|client|bill\s+to)\s*:?\s*([A-Za-z\s]+)',
    'description': r'(?:description|item|service)\s*:?\s*([A-Za-z\s]+)'
}

class RealTimeAnomalyDetector:
    """
    Real-time anomaly detection system that works simultaneously with data ingestion
    """
    
    def __init__(self):
        self.detection_history = []
        self.real_time_stats = {}
        
        # Business rules for different data types
        self.business_rules = {
            'sales': {
                'quantity_tonnes': {'min': 0, 'max': 10000, 'critical': True},
                'sale_price_zar_per_tonne': {'min': 100, 'max': 50000, 'critical': True},
                'revenue_zar': {'min': 0, 'max': 500000000, 'critical': True},
                'date_consistency': {'check_future_dates': True, 'critical': False}
            },
            'expenses': {
                'amount_zar': {'min': 0, 'max': 1000000, 'critical': True},
                'negative_amounts': {'allowed': False, 'critical': True},
                'date_consistency': {'check_future_dates': True, 'critical': False}
            },
            'projects': {
                'duration_days': {'min': 1, 'max': 365, 'critical': True},
                'load_count': {'min': 1, 'max': 100, 'critical': True},
                'estimated_cost_zar': {'min': 0, 'max': 1000000, 'critical': True},
                'actual_cost_zar': {'min': 0, 'max': 1000000, 'critical': True}
            }
        }
    
    def detect_anomalies_real_time(self, df: pd.DataFrame, schema: str, 
                                 file_path: str = None, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Detect anomalies in real-time as data is being ingested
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
            if len(df) > 10:
                ml_anomalies = self._ml_based_anomaly_detection(df, schema)
                detection_results['anomaly_details'].extend(ml_anomalies)
                detection_results['detection_methods_used'].append('ml_based')
            
            # 4. Temporal Anomaly Detection
            if any('date' in col.lower() for col in df.columns):
                temporal_anomalies = self._temporal_anomaly_detection(df, schema)
                detection_results['anomaly_details'].extend(temporal_anomalies)
                detection_results['detection_methods_used'].append('temporal')
            
            # Calculate summary statistics
            detection_results['anomalies_detected'] = len(detection_results['anomaly_details'])
            detection_results['critical_anomalies'] = len([
                a for a in detection_results['anomaly_details'] 
                if a.get('severity', 'low') == 'critical'
            ])
            
            # Calculate risk score
            detection_results['risk_score'] = self._calculate_risk_score(detection_results)
            
            # Generate recommendations
            detection_results['recommendations'] = self._generate_recommendations(detection_results)
            
            # Update real-time statistics
            self._update_real_time_stats(detection_results)
            
            # Prepare detailed anomalies by category with enhanced information
            detailed_anomalies = {
                'statistical': [self._enhance_anomaly_info(a, df) for a in detection_results['anomaly_details'] if a.get('method') in ['z_score', 'iqr']],
                'business_rules': [self._enhance_anomaly_info(a, df) for a in detection_results['anomaly_details'] if a.get('method') == 'business_rules'],
                'ml_based': [self._enhance_anomaly_info(a, df) for a in detection_results['anomaly_details'] if a.get('method') in ['isolation_forest', 'dbscan']],
                'temporal': [self._enhance_anomaly_info(a, df) for a in detection_results['anomaly_details'] if a.get('method') == 'temporal']
            }
            
            detection_results['detailed_anomalies'] = detailed_anomalies
            
            # Store detection history
            self.detection_history.append(detection_results)
            
            # Calculate processing time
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
                        # Determine if this is a critical violation
                        is_critical = critical or row[col] < 0 or row[col] > max_val * 10  # Negative values or extremely high values
                        
                        anomalies.append({
                            'row_index': idx,
                            'column': col,
                            'value': row[col],
                            'method': 'business_rules',
                            'severity': 'critical' if is_critical else 'high',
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
                    
                    # Check for future dates
                    future_dates = df[pd.to_datetime(df[date_col]) > pd.Timestamp.now()]
                    
                    for idx, row in future_dates.iterrows():
                        anomalies.append({
                            'row_index': idx,
                            'column': date_col,
                            'value': row[date_col],
                            'method': 'temporal',
                            'severity': 'medium',
                            'description': f"Future date in {date_col}: {row[date_col]}",
                            'rule': 'No future dates allowed',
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
    
    def _enhance_anomaly_info(self, anomaly: Dict[str, Any], df: pd.DataFrame) -> Dict[str, Any]:
        """Enhance anomaly information with additional context"""
        enhanced = anomaly.copy()
        
        # Add row number for display
        if 'row_index' in anomaly:
            enhanced['row'] = anomaly['row_index'] + 1  # Convert to 1-based indexing
        
        # Add column context
        if 'column' in anomaly and anomaly['column'] in df.columns:
            enhanced['column_name'] = anomaly['column']
            enhanced['column_type'] = str(df[anomaly['column']].dtype)
        
        # Add value formatting
        if 'value' in anomaly:
            if isinstance(anomaly['value'], (int, float)):
                enhanced['formatted_value'] = f"{anomaly['value']:,.2f}"
            else:
                enhanced['formatted_value'] = str(anomaly['value'])
        
        # Add severity color coding
        severity_colors = {
            'critical': '#dc3545',
            'high': '#fd7e14', 
            'medium': '#ffc107',
            'low': '#17a2b8'
        }
        enhanced['severity_color'] = severity_colors.get(anomaly.get('severity', 'low'), '#6c757d')
        
        # Add method icon
        method_icons = {
            'z_score': '📊',
            'iqr': '📈',
            'business_rules': '📋',
            'isolation_forest': '🌲',
            'dbscan': '🔍',
            'temporal': '⏰'
        }
        enhanced['method_icon'] = method_icons.get(anomaly.get('method', 'unknown'), '❓')
        
        return enhanced


class FileCategorizer:
    """
    Class for automatically categorizing files into sales, expenses, and projects
    """
    
    def __init__(self):
        self.categorization_rules = FILE_CATEGORIZATION
        self.schemas = SCHEMAS
    
    def categorize_file(self, file_path: str, file_content: Optional[str] = None) -> Dict[str, Any]:
        """
        Categorize a file based on filename, content, and structure
        
        Args:
            file_path: Path to the file
            file_content: Optional content for PDF files
            
        Returns:
            Dictionary with categorization results
        """
        file_name = Path(file_path).name.lower()
        file_extension = Path(file_path).suffix.lower()
        
        # Initialize scores
        scores = {'sales': 0, 'expenses': 0, 'projects': 0}
        evidence = {'sales': [], 'expenses': [], 'projects': []}
        
        # Score based on filename
        for category, keywords in self.categorization_rules.items():
            category_name = category.replace('_keywords', '')
            for keyword in keywords:
                if keyword in file_name:
                    scores[category_name] += 2
                    evidence[category_name].append(f"Filename contains '{keyword}'")
        
        # Score based on file patterns
        for schema_name, schema_info in self.schemas.items():
            for pattern in schema_info.get('file_patterns', []):
                if pattern.replace('*', '') in file_name:
                    scores[schema_name] += 1
                    evidence[schema_name].append(f"Filename matches pattern '{pattern}'")
        
        # For CSV files, analyze column headers
        if file_extension == '.csv':
            try:
                df = pd.read_csv(file_path, nrows=0)  # Read only headers
                column_headers = [col.lower() for col in df.columns]
                
                # Score based on column headers
                for category, keywords in self.categorization_rules.items():
                    category_name = category.replace('_keywords', '')
                    for keyword in keywords:
                        for header in column_headers:
                            if keyword in header:
                                scores[category_name] += 1
                                evidence[category_name].append(f"Column header '{header}' contains '{keyword}'")
            except Exception as e:
                logger.warning(f"Could not analyze CSV headers: {str(e)}")
        
        # For PDF files, analyze content
        elif file_extension == '.pdf' and file_content:
            content_lower = file_content.lower()
            for category, keywords in self.categorization_rules.items():
                category_name = category.replace('_keywords', '')
                for keyword in keywords:
                    if keyword in content_lower:
                        scores[category_name] += 1
                        evidence[category_name].append(f"Content contains '{keyword}'")
        
        # Determine the most likely category
        max_score = max(scores.values())
        if max_score > 0:
            predicted_category = max(scores, key=scores.get)
            confidence = min(max_score / 5, 1.0)  # Normalize confidence
        else:
            predicted_category = 'unknown'
            confidence = 0.0
        
        return {
            'predicted_category': predicted_category,
            'confidence': confidence,
            'scores': scores,
            'evidence': evidence,
            'file_path': file_path,
            'file_name': file_name
        }
    
    def validate_categorization(self, file_path: str, expected_category: str) -> Dict[str, Any]:
        """
        Validate if a file belongs to the expected category
        
        Args:
            file_path: Path to the file
            expected_category: Expected category (sales, expenses, projects)
            
        Returns:
            Validation results
        """
        categorization = self.categorize_file(file_path)
        
        is_correct = categorization['predicted_category'] == expected_category
        confidence = categorization['confidence']
        
        return {
            'is_correct': is_correct,
            'expected_category': expected_category,
            'predicted_category': categorization['predicted_category'],
            'confidence': confidence,
            'scores': categorization['scores'],
            'evidence': categorization['evidence']
        }


class MenilinksDataValidator:
    """
    Main class for data ingestion, validation, and anomaly detection
    """
    
    def __init__(self, model_path: str = 'rf_validator.joblib'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.imputer = None
        self.feature_columns = []
        self.validation_logs = []
        
        # Initialize real-time anomaly detector
        self.anomaly_detector = RealTimeAnomalyDetector()
        
    def ingest_csv(self, path: str, schema: str) -> pd.DataFrame:
        """
        Ingest CSV file with schema validation and encoding handling
        
        Args:
            path: Path to CSV file
            schema: Schema type ('sales', 'expenses', 'projects')
            
        Returns:
            DataFrame with ingested data
        """
        try:
            logger.info(f"Ingesting CSV file: {path} with schema: {schema}")
            
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(path, encoding=encoding)
                    logger.info(f"Successfully read CSV with encoding: {encoding}")
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                raise ValueError("Could not read CSV with any supported encoding")
            
            # Basic cleaning
            df = df.dropna(how='all')  # Remove completely empty rows
            df = df.reset_index(drop=True)
            
            # Parse dates
            if schema in SCHEMAS:
                date_columns = [col for col, dtype in SCHEMAS[schema]['column_types'].items() 
                              if 'datetime' in str(dtype)]
                for col in date_columns:
                    if col in df.columns:
                        df[col] = pd.to_datetime(df[col], errors='coerce')
            
            logger.info(f"Successfully ingested {len(df)} rows from {path}")
            return df
            
        except Exception as e:
            logger.error(f"Error ingesting CSV {path}: {str(e)}")
            raise
    
    def ingest_pdf(self, path: str) -> Dict[str, Any]:
        """
        Ingest PDF invoice and extract structured information
        
        Args:
            path: Path to PDF file
            
        Returns:
            Dictionary with extracted invoice data
        """
        try:
            logger.info(f"Ingesting PDF invoice: {path}")
            
            # Try using pdfplumber for better text extraction
            try:
                with pdf_open(path) as pdf:
                    text_content = ""
                    for page in pdf.pages:
                        text_content += page.extract_text() or ""
            except:
                # Fallback to PyPDF2
                with open(path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    text_content = ""
                    for page in pdf_reader.pages:
                        text_content += page.extract_text()
            
            # Extract structured data using regex patterns
            extracted_data = {}
            for field, pattern in INVOICE_PATTERNS.items():
                matches = re.findall(pattern, text_content, re.IGNORECASE)
                if matches:
                    extracted_data[field] = matches[0] if len(matches) == 1 else matches
            
            # Enhanced invoice data extraction
            invoice_data = {
                'filename': Path(path).name,
                'pages': len(pdf_reader.pages) if 'pdf_reader' in locals() else 1,
                'text_content': text_content,
                'extracted_data': extracted_data,
                'extraction_timestamp': datetime.now().isoformat(),
                'file_size_kb': Path(path).stat().st_size / 1024,
                'categorization': self.categorize_pdf_content(text_content)
            }
            
            logger.info(f"Successfully extracted structured data from PDF: {path}")
            return invoice_data
            
        except Exception as e:
            logger.error(f"Error ingesting PDF {path}: {str(e)}")
            raise
    
    def categorize_pdf_content(self, text_content: str) -> Dict[str, Any]:
        """
        Categorize PDF content based on extracted text
        
        Args:
            text_content: Extracted text from PDF
            
        Returns:
            Categorization results
        """
        content_lower = text_content.lower()
        
        # Check for invoice-specific keywords
        invoice_indicators = ['invoice', 'bill', 'statement', 'payment', 'amount due', 'total']
        is_invoice = any(indicator in content_lower for indicator in invoice_indicators)
        
        # Check for expense-related content
        expense_indicators = ['expense', 'cost', 'payment', 'labor', 'maintenance', 'utilities']
        is_expense = any(indicator in content_lower for indicator in expense_indicators)
        
        # Check for project-related content
        project_indicators = ['project', 'task', 'load', 'crush', 'wash', 'quality']
        is_project = any(indicator in content_lower for indicator in project_indicators)
        
        return {
            'is_invoice': is_invoice,
            'is_expense': is_expense,
            'is_project': is_project,
            'confidence': {
                'invoice': sum(1 for i in invoice_indicators if i in content_lower) / len(invoice_indicators),
                'expense': sum(1 for i in expense_indicators if i in content_lower) / len(expense_indicators),
                'project': sum(1 for i in project_indicators if i in content_lower) / len(project_indicators)
            }
        }
    
    def validate_schema(self, df: pd.DataFrame, schema: str) -> Dict[str, Any]:
        """
        Validate DataFrame against expected schema
        
        Args:
            df: DataFrame to validate
            schema: Expected schema type
            
        Returns:
            Validation results dictionary
        """
        if schema not in SCHEMAS:
            raise ValueError(f"Unknown schema: {schema}")
        
        schema_def = SCHEMAS[schema]
        required_cols = schema_def['required_columns']
        
        missing_cols = [col for col in required_cols if col not in df.columns]
        extra_cols = [col for col in df.columns if col not in required_cols]
        
        validation_result = {
            'schema_valid': len(missing_cols) == 0,
            'missing_columns': missing_cols,
            'extra_columns': extra_cols,
            'total_columns': len(df.columns),
            'expected_columns': len(required_cols)
        }
        
        logger.info(f"Schema validation for {schema}: {validation_result}")
        return validation_result
    
    def validate_types(self, df: pd.DataFrame, schema: str) -> Dict[str, Any]:
        """
        Validate and cast column types according to schema
        
        Args:
            df: DataFrame to validate
            schema: Schema type
            
        Returns:
            Type validation results
        """
        if schema not in SCHEMAS:
            raise ValueError(f"Unknown schema: {schema}")
        
        schema_def = SCHEMAS[schema]
        type_casting_errors = []
        successful_casts = []
        
        for col, expected_type in schema_def['column_types'].items():
            if col not in df.columns:
                continue
                
            try:
                if 'datetime' in str(expected_type):
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                    successful_casts.append(col)
                elif 'int' in str(expected_type):
                    df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
                    successful_casts.append(col)
                elif 'float' in str(expected_type):
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                    successful_casts.append(col)
                else:
                    df[col] = df[col].astype(str)
                    successful_casts.append(col)
                    
            except Exception as e:
                type_casting_errors.append({
                    'column': col,
                    'error': str(e),
                    'expected_type': expected_type
                })
        
        # Count rows with type casting issues
        problematic_rows = 0
        for col in df.columns:
            if df[col].isna().sum() > 0:
                problematic_rows += df[col].isna().sum()
        
        validation_result = {
            'type_casting_errors': type_casting_errors,
            'successful_casts': successful_casts,
            'problematic_rows': int(problematic_rows),
            'total_rows': len(df)
        }
        
        logger.info(f"Type validation for {schema}: {len(type_casting_errors)} errors")
        return validation_result
    
    def validate_ranges(self, df: pd.DataFrame, schema: str) -> Dict[str, Any]:
        """
        Validate data ranges according to business rules
        
        Args:
            df: DataFrame to validate
            schema: Schema type
            
        Returns:
            Range validation results
        """
        if schema not in SCHEMAS:
            raise ValueError(f"Unknown schema: {schema}")
        
        schema_def = SCHEMAS[schema]
        validation_rules = schema_def.get('validation_rules', {})
        
        range_violations = []
        
        for col, rules in validation_rules.items():
            if col not in df.columns:
                continue
                
            if 'min' in rules:
                min_violations = df[df[col] < rules['min']]
                if len(min_violations) > 0:
                    range_violations.append({
                        'column': col,
                        'rule': f"min >= {rules['min']}",
                        'violating_rows': len(min_violations),
                        'row_ids': min_violations.index.tolist()
                    })
            
            if 'max' in rules:
                max_violations = df[df[col] > rules['max']]
                if len(max_violations) > 0:
                    range_violations.append({
                        'column': col,
                        'rule': f"max <= {rules['max']}",
                        'violating_rows': len(max_violations),
                        'row_ids': max_violations.index.tolist()
                    })
        
        validation_result = {
            'range_violations': range_violations,
            'total_violations': len(range_violations),
            'total_rows': len(df)
        }
        
        logger.info(f"Range validation for {schema}: {len(range_violations)} violations")
        return validation_result
    
    def deduplicate(self, df: pd.DataFrame, key_columns: List[str]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Remove duplicate records based on key columns
        
        Args:
            df: DataFrame to deduplicate
            key_columns: Columns to use for duplicate detection
            
        Returns:
            Tuple of (deduplicated DataFrame, deduplication stats)
        """
        initial_count = len(df)
        
        # Find duplicates
        duplicates = df.duplicated(subset=key_columns, keep='first')
        duplicate_count = duplicates.sum()
        
        # Remove duplicates
        df_clean = df.drop_duplicates(subset=key_columns, keep='first')
        df_clean = df_clean.reset_index(drop=True)
        
        stats = {
            'initial_rows': initial_count,
            'duplicate_rows': int(duplicate_count),
            'final_rows': len(df_clean),
            'removed_rows': int(initial_count - len(df_clean))
        }
        
        logger.info(f"Deduplication: removed {duplicate_count} duplicate rows")
        return df_clean, stats
    
    def referential_integrity_check(self, df_main: pd.DataFrame, df_ref: pd.DataFrame,
                                 key: str) -> Dict[str, Any]:
        """
        Check referential integrity between main and reference DataFrames
        
        Args:
            df_main: Main DataFrame with foreign key
            df_ref: Reference DataFrame with primary key
            key: Column name for the foreign key in main DataFrame
            
        Returns:
            Referential integrity check results
        """
        if key not in df_main.columns:
            raise ValueError(f"Foreign key column {key} not found in main DataFrame")
        
        # Find the primary key column in the reference DataFrame
        # For now, assume it's the first column that ends with '_ID' or is 'Sale_ID'
        primary_key_col = None
        for col in df_ref.columns:
            if col.endswith('_ID') or col == 'Sale_ID':
                primary_key_col = col
                break
        
        if primary_key_col is None:
            raise ValueError(f"Could not find primary key column in reference DataFrame")
        
        # Find orphaned records (records in main DataFrame that don't have matching references)
        orphaned_records = df_main[~df_main[key].isin(df_ref[primary_key_col])]
        
        # Find missing reference records
        missing_refs = df_main[key].unique()
        existing_refs = df_ref[primary_key_col].unique()
        missing_refs = [ref for ref in missing_refs if ref not in existing_refs]
        
        integrity_result = {
            'total_main_records': len(df_main),
            'total_ref_records': len(df_ref),
            'foreign_key_column': key,
            'primary_key_column': primary_key_col,
            'orphaned_records': len(orphaned_records),
            'missing_references': len(missing_refs),
            'integrity_score': 1 - (len(orphaned_records) / len(df_main)) if len(df_main) > 0 else 1
        }
        
        logger.info(f"Referential integrity check: {integrity_result['integrity_score']:.2%} integrity")
        return integrity_result
    
    def impute_missing(self, df: pd.DataFrame, strategy: str = 'median') -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Impute missing values using specified strategy
        
        Args:
            df: DataFrame with missing values
            strategy: Imputation strategy ('median', 'mean', 'mode', 'knn')
            
        Returns:
            Tuple of (imputed DataFrame, imputation metadata)
        """
        df_imputed = df.copy()
        imputation_metadata = {}
        
        for col in df.columns:
            if df[col].isna().sum() > 0:
                missing_count = df[col].isna().sum()
                
                if df[col].dtype in ['int64', 'float64']:
                    if strategy == 'median':
                        imputed_value = df[col].median()
                        df_imputed[col] = df[col].fillna(imputed_value)
                    elif strategy == 'mean':
                        imputed_value = df[col].mean()
                        df_imputed[col] = df[col].fillna(imputed_value)
                    elif strategy == 'knn':
                        # Simple KNN imputation for numeric columns
                        imputer = KNNImputer(n_neighbors=3)
                        df_imputed[col] = imputer.fit_transform(df[[col]]).flatten()
                    
                    imputation_metadata[col] = {
                        'strategy': strategy,
                        'missing_count': int(missing_count),
                        'imputed_value': float(imputed_value) if strategy != 'knn' else 'knn_imputed'
                    }
                else:
                    # Categorical imputation
                    mode_value = df[col].mode().iloc[0] if len(df[col].mode()) > 0 else 'Unknown'
                    df_imputed[col] = df[col].fillna(mode_value)
                    
                    imputation_metadata[col] = {
                        'strategy': 'mode',
                        'missing_count': int(missing_count),
                        'imputed_value': str(mode_value)
                    }
        
        logger.info(f"Imputed missing values using {strategy} strategy")
        return df_imputed, imputation_metadata
    
    def feature_engineering(self, df: pd.DataFrame, schema: str) -> Tuple[pd.DataFrame, List[str]]:
        """
        Create engineered features for anomaly detection
        
        Args:
            df: DataFrame to engineer features for
            schema: Schema type for context-specific features
            
        Returns:
            Tuple of (DataFrame with features, list of feature column names)
        """
        df_features = df.copy()
        feature_columns = []
        
        # Common temporal features
        date_columns = [col for col in df.columns if 'Date' in col and df[col].dtype == 'datetime64[ns]']
        
        for date_col in date_columns:
            df_features[f'{date_col}_day_of_week'] = df_features[date_col].dt.dayofweek
            df_features[f'{date_col}_month'] = df_features[date_col].dt.month
            df_features[f'{date_col}_quarter'] = df_features[date_col].dt.quarter
            df_features[f'{date_col}_year'] = df_features[date_col].dt.year
            
            feature_columns.extend([
                f'{date_col}_day_of_week',
                f'{date_col}_month',
                f'{date_col}_quarter',
                f'{date_col}_year'
            ])
        
        # Schema-specific features
        if schema == 'sales':
            if 'Quantity_tonnes' in df.columns and 'Sale_Price_ZAR_per_tonne' in df.columns:
                df_features['revenue_per_tonne'] = df_features['Sale_Price_ZAR_per_tonne']
                df_features['quantity_price_ratio'] = df_features['Quantity_tonnes'] / df_features['Sale_Price_ZAR_per_tonne']
                feature_columns.extend(['revenue_per_tonne', 'quantity_price_ratio'])
        
        elif schema == 'expenses':
            if 'Amount_ZAR' in df.columns:
                df_features['expense_amount_log'] = np.log1p(df_features['Amount_ZAR'])
                feature_columns.append('expense_amount_log')
        
        elif schema == 'projects':
            if 'Duration_Days' in df.columns and 'Estimated_Cost_ZAR' in df.columns:
                df_features['cost_per_day'] = df_features['Estimated_Cost_ZAR'] / df_features['Duration_Days']
                df_features['cost_efficiency'] = df_features['Estimated_Cost_ZAR'] / df_features['Actual_Cost_ZAR']
                feature_columns.extend(['cost_per_day', 'cost_efficiency'])
        
        # Encode categorical variables
        categorical_columns = df.select_dtypes(include=['object']).columns
        for col in categorical_columns:
            if col in df_features.columns:
                le = LabelEncoder()
                df_features[f'{col}_encoded'] = le.fit_transform(df_features[col].astype(str))
                feature_columns.append(f'{col}_encoded')
                self.label_encoders[col] = le
        
        logger.info(f"Engineered {len(feature_columns)} features for {schema} schema")
        return df_features, feature_columns
    
    def train_rf_validator(self, clean_df: pd.DataFrame, target_column: Optional[str] = None,
                          schema: str = 'general') -> Dict[str, Any]:
        """
        Train Random Forest model for anomaly detection
        
        Args:
            clean_df: Clean DataFrame for training
            target_column: Target column for supervised learning (if None, use unsupervised)
            schema: Schema type for context
            
        Returns:
            Training results and model metadata
        """
        logger.info(f"Training Random Forest validator for {schema} schema")
        
        # Prepare features
        df_features, feature_cols = self.feature_engineering(clean_df, schema)
        self.feature_columns = feature_cols
        
        # Select numeric features for training
        numeric_features = df_features[feature_cols].select_dtypes(include=[np.number])
        
        if target_column and target_column in clean_df.columns:
            # Supervised learning
            y = clean_df[target_column]
            X = numeric_features
            
            # Remove rows with missing target
            valid_mask = ~(X.isna().any(axis=1) | y.isna())
            X = X[valid_mask]
            y = y[valid_mask]
            
            if len(X) == 0:
                raise ValueError("No valid data for training after removing missing values")
            
            # Train classifier
            rf_model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_leaf=5,
                random_state=42
            )
            
            # Grid search for hyperparameter tuning
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [5, 10, 15],
                'min_samples_leaf': [2, 5, 10]
            }
            
            # Time series cross-validation for temporal data
            tscv = TimeSeriesSplit(n_splits=3)
            grid_search = GridSearchCV(
                rf_model, param_grid, cv=tscv, scoring='f1', n_jobs=-1
            )
            
            grid_search.fit(X, y)
            self.model = grid_search.best_estimator_
            
            # Evaluate model
            y_pred = self.model.predict(X)
            precision = precision_score(y, y_pred, average='weighted')
            recall = recall_score(y, y_pred, average='weighted')
            f1 = f1_score(y, y_pred, average='weighted')
            
            training_results = {
                'model_type': 'RandomForestClassifier',
                'best_params': grid_search.best_params_,
                'best_score': grid_search.best_score_,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'feature_importance': dict(zip(feature_cols, self.model.feature_importances_))
            }
            
        else:
            # Unsupervised learning - use regression on a derived target
            if 'Amount_ZAR' in clean_df.columns:
                target = clean_df['Amount_ZAR']
            elif 'Revenue_ZAR' in clean_df.columns:
                target = clean_df['Revenue_ZAR']
            elif 'Actual_Cost_ZAR' in clean_df.columns:
                target = clean_df['Actual_Cost_ZAR']
            else:
                # Create a synthetic target based on available numeric columns
                numeric_cols = clean_df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    target = clean_df[numeric_cols].sum(axis=1)
                else:
                    raise ValueError("No suitable target column found for training")
            
            X = numeric_features
            valid_mask = ~(X.isna().any(axis=1) | target.isna())
            X = X[valid_mask]
            y = target[valid_mask]
            
            if len(X) == 0:
                raise ValueError("No valid data for training after removing missing values")
            
            # Train regressor
            rf_model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                min_samples_leaf=5,
                random_state=42
            )
            
            # Grid search
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [5, 10, 15],
                'min_samples_leaf': [2, 5, 10]
            }
            
            tscv = TimeSeriesSplit(n_splits=3)
            grid_search = GridSearchCV(
                rf_model, param_grid, cv=tscv, scoring='neg_mean_squared_error', n_jobs=-1
            )
            
            grid_search.fit(X, y)
            self.model = grid_search.best_estimator_
            
            # Evaluate model
            y_pred = self.model.predict(X)
            rmse = np.sqrt(mean_squared_error(y, y_pred))
            mape = mean_absolute_percentage_error(y, y_pred)
            
            training_results = {
                'model_type': 'RandomForestRegressor',
                'best_params': grid_search.best_params_,
                'best_score': grid_search.best_score_,
                'rmse': rmse,
                'mape': mape,
                'feature_importance': dict(zip(feature_cols, self.model.feature_importances_))
            }
        
        # Save model
        self.save_model(self.model, self.model_path)
        
        logger.info(f"Training completed. Model saved to {self.model_path}")
        return training_results
    
    def predict_and_flag(self, df: pd.DataFrame, threshold: float = 0.95) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Predict anomalies and flag suspicious records
        
        Args:
            df: DataFrame to analyze
            threshold: Threshold for anomaly detection (percentile)
            
        Returns:
            Tuple of (DataFrame with flags, prediction results)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train_rf_validator first.")
        
        # Prepare features
        df_features, _ = self.feature_engineering(df, 'general')
        numeric_features = df_features[self.feature_columns].select_dtypes(include=[np.number])
        
        # Handle missing values in features
        numeric_features = numeric_features.fillna(0)
        
        if isinstance(self.model, RandomForestClassifier):
            # Classification approach
            anomaly_probs = self.model.predict_proba(numeric_features)
            anomaly_scores = np.max(anomaly_probs, axis=1)
            flags = anomaly_scores < threshold
            
        else:
            # Regression approach - use residuals
            predictions = self.model.predict(numeric_features)
            
            # Calculate residuals (assuming we have the target column)
            target_col = None
            for col in ['Amount_ZAR', 'Revenue_ZAR', 'Actual_Cost_ZAR']:
                if col in df.columns:
                    target_col = col
                    break
            
            if target_col:
                actual_values = df[target_col].fillna(0)
                residuals = np.abs(actual_values - predictions)
                residual_threshold = np.percentile(residuals, threshold * 100)
                flags = residuals > residual_threshold
                anomaly_scores = 1 - (residuals / np.max(residuals))
            else:
                # Use prediction variance as anomaly score
                anomaly_scores = np.var(predictions)
                flags = np.full(len(df), False)  # No flags without target
        
        # Add flags to DataFrame
        df_flagged = df.copy()
        df_flagged['anomaly_score'] = anomaly_scores
        df_flagged['is_anomaly'] = flags
        
        # Generate explanations for flagged records
        explanations = []
        for idx, is_flag in enumerate(flags):
            if is_flag:
                if hasattr(self.model, 'feature_importances_'):
                    # Get top contributing features
                    feature_importance = dict(zip(self.feature_columns, self.model.feature_importances_))
                    top_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:3]
                    explanation = f"Top features: {', '.join([f'{f[0]}({f[1]:.3f})' for f in top_features])}"
                else:
                    explanation = "Anomaly detected based on model predictions"
                
                explanations.append({
                    'row_index': idx,
                    'record_id': str(df.iloc[idx].get('ID', idx)),
                    'anomaly_score': float(anomaly_scores[idx]),
                    'explanation': explanation
                })
        
        prediction_results = {
            'total_records': len(df),
            'flagged_records': int(flags.sum()),
            'flag_percentage': float(flags.sum() / len(df) * 100),
            'explanations': explanations,
            'anomaly_score_stats': {
                'mean': float(np.mean(anomaly_scores)),
                'std': float(np.std(anomaly_scores)),
                'min': float(np.min(anomaly_scores)),
                'max': float(np.max(anomaly_scores))
            }
        }
        
        logger.info(f"Anomaly detection: {flags.sum()} records flagged out of {len(df)}")
        return df_flagged, prediction_results
    
    def save_model(self, model: Any, path: str) -> None:
        """Save trained model to disk"""
        try:
            joblib.dump(model, path)
            logger.info(f"Model saved to {path}")
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
            raise
    
    def load_model(self, path: str) -> None:
        """Load trained model from disk"""
        try:
            self.model = joblib.load(path)
            logger.info(f"Model loaded from {path}")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def generate_validation_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive validation report
        
        Args:
            results: Dictionary containing all validation results
            
        Returns:
            Formatted validation report
        """
        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_records_processed': results.get('total_records', 0),
                'validation_status': 'PASS' if results.get('validation_errors', 0) == 0 else 'FAIL',
                'anomaly_detection': {
                    'total_flagged': results.get('anomaly_results', {}).get('flagged_records', 0),
                    'flag_percentage': results.get('anomaly_results', {}).get('flag_percentage', 0)
                }
            },
            'validation_details': {
                'schema_validation': results.get('schema_validation', {}),
                'type_validation': results.get('type_validation', {}),
                'range_validation': results.get('range_validation', {}),
                'deduplication': results.get('deduplication', {}),
                'referential_integrity': results.get('referential_integrity', {}),
                'imputation': results.get('imputation', {})
            },
            'anomaly_detection': results.get('anomaly_results', {}),
            'recommendations': self._generate_recommendations(results)
        }
        
        return report
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on validation results"""
        recommendations = []
        
        # Schema validation recommendations
        schema_val = results.get('schema_validation', {})
        if not schema_val.get('schema_valid', True):
            missing_cols = schema_val.get('missing_columns', [])
            if missing_cols:
                recommendations.append(f"Add missing columns: {', '.join(missing_cols)}")
        
        # Type validation recommendations
        type_val = results.get('type_validation', {})
        if type_val.get('type_casting_errors'):
            recommendations.append("Review and fix data type issues in problematic columns")
        
        # Range validation recommendations
        range_val = results.get('range_validation', {})
        if range_val.get('range_violations'):
            recommendations.append("Review business rules and data quality for range violations")
        
        # Anomaly detection recommendations
        anomaly_results = results.get('anomaly_results', {})
        flag_percentage = anomaly_results.get('flag_percentage', 0)
        if flag_percentage > 10:
            recommendations.append(f"High anomaly rate ({flag_percentage:.1f}%). Review data quality and business processes.")
        elif flag_percentage > 5:
            recommendations.append(f"Moderate anomaly rate ({flag_percentage:.1f}%). Consider reviewing flagged records.")
        
        if not recommendations:
            recommendations.append("Data quality appears good. Continue monitoring.")
        
        return recommendations
    
    def run_full_pipeline(self, csv_path: str, schema: str, 
                         reference_df: Optional[pd.DataFrame] = None,
                         reference_key: Optional[str] = None) -> Dict[str, Any]:
        """
        Run complete data validation pipeline
        
        Args:
            csv_path: Path to CSV file
            schema: Schema type
            reference_df: Reference DataFrame for integrity checks
            reference_key: Key column for referential integrity
            
        Returns:
            Complete validation results
        """
        logger.info(f"Starting full validation pipeline for {csv_path}")
        
        try:
            # 1. Ingest data
            df = self.ingest_csv(csv_path, schema)
            
            # 2. Validate schema
            schema_validation = self.validate_schema(df, schema)
            
            # 3. Validate types
            type_validation = self.validate_types(df, schema)
            
            # 4. Validate ranges
            range_validation = self.validate_ranges(df, schema)
            
            # 5. Deduplicate
            df_clean, dedup_stats = self.deduplicate(df, ['ID'] if 'ID' in df.columns else df.columns[:1])
            
            # 6. Referential integrity check
            ref_integrity = {}
            if reference_df is not None and reference_key is not None:
                ref_integrity = self.referential_integrity_check(df_clean, reference_df, reference_key)
            
            # 7. Impute missing values
            df_imputed, imputation_metadata = self.impute_missing(df_clean)
            
            # 8. Feature engineering
            df_features, feature_cols = self.feature_engineering(df_imputed, schema)
            
            # 9. Train model (if not already trained)
            if self.model is None:
                training_results = self.train_rf_validator(df_features, schema=schema)
            else:
                training_results = {'model_status': 'already_trained'}
            
            # 10. Predict anomalies
            df_flagged, anomaly_results = self.predict_and_flag(df_features)
            
            # 11. Compile results
            pipeline_results = {
                'total_records': len(df),
                'schema_validation': schema_validation,
                'type_validation': type_validation,
                'range_validation': range_validation,
                'deduplication': dedup_stats,
                'referential_integrity': ref_integrity,
                'imputation': imputation_metadata,
                'training_results': training_results,
                'anomaly_results': anomaly_results,
                'cleaned_data_path': csv_path.replace('.csv', '_cleaned.csv')
            }
            
            # Save cleaned data
            df_flagged.to_csv(pipeline_results['cleaned_data_path'], index=False)
            
            # Generate report
            validation_report = self.generate_validation_report(pipeline_results)
            
            logger.info("Full validation pipeline completed successfully")
            return validation_report
            
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            raise
    
    def save_to_django_backend(self, df: pd.DataFrame, schema: str, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Save validated data to Django backend models
        
        Args:
            df: Validated DataFrame
            schema: Schema type (sales, expenses, projects)
            user_id: ID of the user uploading the data
            
        Returns:
            Dictionary with save results
        """
        try:
            logger.info(f"Saving {len(df)} records to Django backend for schema: {schema}")
            
            if user_id:
                user = get_user_model().objects.get(id=user_id)
            else:
                user = get_user_model().objects.first()  # Default user
            
            saved_records = 0
            errors = []
            
            with transaction.atomic():
                if schema == 'sales':
                    saved_records, errors = self._save_sales_data(df, user)
                elif schema == 'expenses':
                    saved_records, errors = self._save_expenses_data(df, user)
                elif schema == 'projects':
                    saved_records, errors = self._save_projects_data(df, user)
                else:
                    raise ValueError(f"Unknown schema: {schema}")
            
            return {
                'schema': schema,
                'total_records': len(df),
                'saved_records': saved_records,
                'errors': errors,
                'success_rate': saved_records / len(df) if len(df) > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"Error saving to Django backend: {str(e)}")
            raise
    
    def _save_sales_data(self, df: pd.DataFrame, user) -> Tuple[int, List[str]]:
        """Save sales data to Django models"""
        saved_records = 0
        errors = []
        
        for _, row in df.iterrows():
            try:
                # Create or get customer
                customer_name = row.get('Customer', 'Unknown Customer')
                customer, created = Customer.objects.get_or_create(
                    name=customer_name,
                    defaults={'email': f'{customer_name.lower().replace(" ", ".")}@example.com'}
                )
                
                # Create sale record
                sale = Sale.objects.create(
                    sale_date=pd.to_datetime(row['Sale_Date']).date(),
                    customer=customer_name,
                    material_status=row.get('Material_Status', 'Unknown'),
                    quantity_kg=float(row.get('Quantity_tonnes', 0)) * 1000,  # Convert to kg
                    sale_price_per_kg=float(row.get('Sale_Price_ZAR_per_tonne', 0)) / 1000,  # Convert to per kg
                    cost_price_per_kg=0,  # Default value
                    revenue=float(row.get('Revenue_ZAR', 0)),
                    direct_cost=0,  # Default value
                    gross_profit=float(row.get('Revenue_ZAR', 0))  # Default to revenue
                )
                saved_records += 1
                
            except Exception as e:
                errors.append(f"Row {saved_records + len(errors) + 1}: {str(e)}")
        
        return saved_records, errors
    
    def _save_expenses_data(self, df: pd.DataFrame, user) -> Tuple[int, List[str]]:
        """Save expenses data to Django models"""
        saved_records = 0
        errors = []
        
        for _, row in df.iterrows():
            try:
                # Create expense record
                expense = ProjectExpense.objects.create(
                    date=pd.to_datetime(row['Expense_Date']).date(),
                    amount=float(row.get('Amount_ZAR', 0)),
                    category=row.get('Category', 'Other'),
                    description=row.get('Notes', ''),
                    vendor_name='Unknown Vendor',
                    created_by=user
                )
                saved_records += 1
                
            except Exception as e:
                errors.append(f"Row {saved_records + len(errors) + 1}: {str(e)}")
        
        return saved_records, errors
    
    def _save_projects_data(self, df: pd.DataFrame, user) -> Tuple[int, List[str]]:
        """Save projects data to Django models"""
        saved_records = 0
        errors = []
        
        for _, row in df.iterrows():
            try:
                # Create project record
                project = Project.objects.create(
                    project_id=row.get('Project_ID', f'MLK-PJ-{saved_records + 100}'),
                    name=f"Project {row.get('Project_ID', saved_records + 100)}",
                    description=f"{row.get('Task_Type', 'Unknown')} task",
                    task_type=row.get('Task_Type', 'Loading'),
                    material_status=row.get('Material_Status', 'Uncrushed'),
                    start_date=pd.to_datetime(row['Start_Date']).date(),
                    end_date=pd.to_datetime(row['End_Date']).date(),
                    duration_days=int(row.get('Duration_Days', 0)),
                    budget=float(row.get('Estimated_Cost_ZAR', 0)),
                    actual_cost=float(row.get('Actual_Cost_ZAR', 0)),
                    load_count=int(row.get('Load_Count', 0)),
                    created_by=user
                )
                saved_records += 1
                
            except Exception as e:
                errors.append(f"Row {saved_records + len(errors) + 1}: {str(e)}")
        
        return saved_records, errors
    
    def process_file_with_categorization(self, file_path: str, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Process a file with automatic categorization, real-time anomaly detection, and backend integration
        
        Args:
            file_path: Path to the file (CSV or PDF)
            user_id: ID of the user uploading the file
            
        Returns:
            Complete processing results with real-time anomaly detection
        """
        logger.info(f"Processing file with categorization and real-time anomaly detection: {file_path}")
        
        try:
            file_extension = Path(file_path).suffix.lower()
            
            # Initialize categorizer
            categorizer = FileCategorizer()
            
            if file_extension == '.csv':
                # Process CSV file
                categorization = categorizer.categorize_file(file_path)
                predicted_schema = categorization['predicted_category']
                
                if predicted_schema in SCHEMAS:
                    # Load data for anomaly detection
                    df = pd.read_csv(file_path)
                    
                    # Perform real-time anomaly detection
                    anomaly_results = self.anomaly_detector.detect_anomalies_real_time(
                        df, predicted_schema, file_path, user_id
                    )
                    
                    # Generate anomaly summary for display
                    anomaly_summary = self.anomaly_detector.get_anomaly_summary(anomaly_results)
                    
                    # Run full validation pipeline
                    validation_results = self.run_full_pipeline(file_path, predicted_schema)
                    
                    # Save to Django backend
                    backend_results = self.save_to_django_backend(df, predicted_schema, user_id)
                    
                    return {
                        'file_path': file_path,
                        'categorization': categorization,
                        'anomaly_detection': anomaly_results,
                        'anomaly_summary': anomaly_summary,
                        'validation_results': validation_results,
                        'backend_results': backend_results,
                        'processing_status': 'completed_with_anomalies' if anomaly_results['anomalies_detected'] > 0 else 'completed',
                        'detailed_anomalies': anomaly_results.get('detailed_anomalies', {})
                    }
                else:
                    return {
                        'file_path': file_path,
                        'categorization': categorization,
                        'error': f"Could not determine schema for file: {file_path}",
                        'processing_status': 'failed'
                    }
            
            elif file_extension == '.pdf':
                # Process PDF file
                pdf_data = self.ingest_pdf(file_path)
                categorization = categorizer.categorize_file(file_path, pdf_data['text_content'])
                
                # For PDFs, we typically extract data but don't save to backend directly
                # Instead, we return the extracted data for manual review
                return {
                    'file_path': file_path,
                    'categorization': categorization,
                    'pdf_data': pdf_data,
                    'processing_status': 'extracted',
                    'message': 'PDF data extracted. Manual review required for backend integration.'
                }
            
            else:
                return {
                    'file_path': file_path,
                    'error': f"Unsupported file type: {file_extension}",
                    'processing_status': 'failed'
                }
                
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return {
                'file_path': file_path,
                'error': str(e),
                'processing_status': 'failed'
            }


# Utility functions for anomaly detection display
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


# Utility functions for standalone use
def create_sample_sales_data(n_samples: int = 50) -> pd.DataFrame:
    """Create synthetic sales data for testing"""
    np.random.seed(42)
    
    dates = pd.date_range('2023-01-01', '2024-12-31', periods=n_samples)
    customers = ['Mining Corp A', 'Mining Corp B', 'Mining Corp C', 'Mining Corp D']
    regions = ['North', 'South', 'East', 'West']
    materials = ['Crushed', 'Uncrushed', 'Tailings']
    
    data = {
        'Sale_ID': [f'S{i+1:04d}' for i in range(n_samples)],
        'Sale_Date': dates,
        'Customer': np.random.choice(customers, n_samples),
        'Region': np.random.choice(regions, n_samples),
        'Material_Status': np.random.choice(materials, n_samples),
        'Quantity_tonnes': np.random.uniform(100, 5000, n_samples),
        'Sale_Price_ZAR_per_tonne': np.random.uniform(500, 15000, n_samples),
        'Revenue_ZAR': np.random.uniform(50000, 75000000, n_samples)
    }
    
    # Add some anomalies
    data['Quantity_tonnes'][0] = 50000  # Unusually high
    data['Sale_Price_ZAR_per_tonne'][1] = 50000  # Unusually high price
    data['Revenue_ZAR'][2] = 0  # Zero revenue
    
    return pd.DataFrame(data)


def create_sample_expenses_data(n_samples: int = 50) -> pd.DataFrame:
    """Create synthetic expenses data for testing"""
    np.random.seed(42)
    
    dates = pd.date_range('2023-01-01', '2024-12-31', periods=n_samples)
    categories = ['Labor', 'Maintenance', 'Utilities', 'Chemicals', 'Admin']
    
    data = {
        'Expense_ID': [f'E{i+1:04d}' for i in range(n_samples)],
        'Expense_Date': dates,
        'Category': np.random.choice(categories, n_samples),
        'Amount_ZAR': np.random.uniform(1000, 50000, n_samples),
        'Related_Sale_ID': [f'S{np.random.randint(1, 1000):04d}' for _ in range(n_samples)],
        'Notes': [''] * n_samples
    }
    
    # Add some anomalies
    data['Amount_ZAR'][0] = 500000  # Unusually high expense
    data['Amount_ZAR'][1] = -1000  # Negative amount
    
    return pd.DataFrame(data)


def create_sample_projects_data(n_samples: int = 50) -> pd.DataFrame:
    """Create synthetic projects data for testing"""
    np.random.seed(42)
    
    start_dates = pd.date_range('2023-01-01', '2024-12-31', periods=n_samples)
    task_types = ['Loading', 'Crushing', 'Washing', 'Weighing', 'Quality Testing', 'Transport']
    materials = ['Crushed', 'Uncrushed', 'Tailings']
    
    data = {
        'Project_ID': [f'MLK-PJ-{i+100:03d}' for i in range(n_samples)],
        'Task_Type': np.random.choice(task_types, n_samples),
        'Load_Count': np.random.randint(1, 20, n_samples),
        'Material_Status': np.random.choice(materials, n_samples),
        'Start_Date': start_dates,
        'End_Date': [start + timedelta(days=np.random.randint(1, 30)) for start in start_dates],
        'Duration_Days': np.random.randint(1, 30, n_samples),
        'Estimated_Cost_ZAR': np.random.uniform(50000, 500000, n_samples),
        'Actual_Cost_ZAR': np.random.uniform(50000, 500000, n_samples)
    }
    
    # Calculate actual duration
    data['Duration_Days'] = [(pd.to_datetime(data['End_Date'][i]) - data['Start_Date'][i]).days 
                            for i in range(n_samples)]
    
    # Add some anomalies
    data['Duration_Days'][0] = 400  # Unusually long project
    data['Actual_Cost_ZAR'][1] = 0  # Zero cost
    data['Estimated_Cost_ZAR'][2] = 10000000  # Unusually high estimate
    
    return pd.DataFrame(data)


if __name__ == "__main__":
    # Example usage of enhanced data ingestion and validation system with real-time anomaly detection
    print("=== Menilinks BI Platform - Enhanced Data Ingestion and Real-Time Anomaly Detection ===")
    
    # Initialize validator and categorizer
    validator = MenilinksDataValidator()
    categorizer = FileCategorizer()
    
    # Test files to process
    test_files = [
        'menilinks_projects_1.csv',
        'menilinks_expenses_1.csv', 
        'sample_sales.csv',
        'menilinks_invoice_1.pdf'
    ]
    
    print(f"\nProcessing {len(test_files)} test files with real-time anomaly detection...")
    
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"\n--- Processing: {file_path} ---")
            
            try:
                # Process file with automatic categorization and real-time anomaly detection
                results = validator.process_file_with_categorization(file_path)
                
                print(f"File: {file_path}")
                print(f"Processing Status: {results.get('processing_status', 'unknown')}")
                
                if 'categorization' in results:
                    cat = results['categorization']
                    print(f"Predicted Category: {cat.get('predicted_category', 'unknown')}")
                    print(f"Confidence: {cat.get('confidence', 0):.2%}")
                
                # Display real-time anomaly detection results
                if 'anomaly_detection' in results:
                    anomaly = results['anomaly_detection']
                    print(f"\n🚨 REAL-TIME ANOMALY DETECTION RESULTS:")
                    print(f"   Total Records: {anomaly.get('total_records', 0)}")
                    print(f"   Anomalies Detected: {anomaly.get('anomalies_detected', 0)}")
                    print(f"   Critical Anomalies: {anomaly.get('critical_anomalies', 0)}")
                    print(f"   Risk Score: {anomaly.get('risk_score', 0):.1f}%")
                    print(f"   Processing Time: {anomaly.get('processing_time', 0):.2f} seconds")
                    
                    # Show detection methods used
                    methods = anomaly.get('detection_methods_used', [])
                    print(f"   Detection Methods: {', '.join(methods)}")
                    
                    # Show recommendations
                    recommendations = anomaly.get('recommendations', [])
                    if recommendations:
                        print(f"\n📋 RECOMMENDATIONS:")
                        for rec in recommendations:
                            print(f"   • {rec}")
                    
                    # Show top anomalies
                    anomaly_details = anomaly.get('anomaly_details', [])
                    if anomaly_details:
                        print(f"\n🔍 TOP ANOMALIES DETECTED:")
                        # Sort by severity (critical, high, medium, low)
                        severity_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
                        sorted_anomalies = sorted(anomalies, key=lambda x: severity_order.get(x.get('severity', 'low'), 0), reverse=True)
                        
                        for i, anomaly_detail in enumerate(sorted_anomalies[:5]):  # Show top 5
                            severity = anomaly_detail.get('severity', 'low')
                            method = anomaly_detail.get('method', 'unknown')
                            description = anomaly_detail.get('description', 'No description')
                            print(f"   {i+1}. [{severity.upper()}] {method}: {description}")
                
                if 'backend_results' in results:
                    backend = results['backend_results']
                    print(f"\n💾 Backend Save: {backend.get('saved_records', 0)}/{backend.get('total_records', 0)} records")
                    print(f"   Success Rate: {backend.get('success_rate', 0):.2%}")
                
                if 'error' in results:
                    print(f"❌ Error: {results['error']}")
                
            except Exception as e:
                print(f"❌ Error processing {file_path}: {str(e)}")
        else:
            print(f"⚠️ File not found: {file_path}")
    
    print("\n=== Processing Complete ===")
    
    # Demonstrate real-time anomaly detection statistics
    print("\n=== Real-Time Anomaly Detection Statistics ===")
    stats = validator.anomaly_detector.get_real_time_stats()
    for schema, schema_stats in stats.items():
        print(f"\n📊 {schema.upper()} Statistics:")
        print(f"   Files Processed: {schema_stats.get('total_files_processed', 0)}")
        print(f"   Records Processed: {schema_stats.get('total_records_processed', 0)}")
        print(f"   Total Anomalies: {schema_stats.get('total_anomalies_detected', 0)}")
        print(f"   Critical Anomalies: {schema_stats.get('total_critical_anomalies', 0)}")
        print(f"   Average Risk Score: {schema_stats.get('average_risk_score', 0):.1f}%")
    
    print("\n=== Enhanced Data Ingestion System with Real-Time Anomaly Detection Ready ===")
    print("The system can now:")
    print("1. ✅ Automatically categorize CSV and PDF files")
    print("2. ✅ Validate data against predefined schemas")
    print("3. 🚨 Detect anomalies in REAL-TIME using multiple ML algorithms")
    print("4. 📊 Provide immediate feedback on data quality issues")
    print("5. 💾 Save validated data to Django backend")
    print("6. 📋 Generate comprehensive anomaly reports")
    print("7. ⚡ Process files simultaneously with anomaly detection")
