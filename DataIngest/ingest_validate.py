"""
Enhanced Data Ingestion and Validation System for MeniLinks BI Platform
Provides advanced file categorization, validation, and anomaly detection
"""

import pandas as pd
import numpy as np
import logging
import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class FileCategorizer:
    """
    Advanced file categorization system that automatically identifies data types
    and schemas based on column names, data patterns, and content analysis
    """
    
    def __init__(self):
        self.schema_patterns = {
            'sales_data': {
                'required_columns': ['Sale_Date', 'Customer', 'Material_Status', 'Quantity_KG'],
                'optional_columns': ['Sale_Price_per_KG', 'Cost_Price_per_KG', 'Revenue', 'Gross_Profit'],
                'keywords': ['sale', 'customer', 'revenue', 'profit', 'quantity'],
                'confidence_threshold': 0.7
            },
            'project_data': {
                'required_columns': ['Project_ID', 'Task_Type', 'Load_Count', 'Duration_Days'],
                'optional_columns': ['Material_Status', 'Start_Date', 'End_Date', 'Cost_ZAR'],
                'keywords': ['project', 'task', 'duration', 'load', 'cost'],
                'confidence_threshold': 0.7
            },
            'expense_data': {
                'required_columns': ['Expense_Date', 'Category', 'Amount_ZAR'],
                'optional_columns': ['Description', 'Department', 'Project', 'Invoice_Number'],
                'keywords': ['expense', 'cost', 'amount', 'category', 'invoice'],
                'confidence_threshold': 0.7
            },
            'weighbridge_data': {
                'required_columns': ['Ticket_Number', 'Vehicle_Registration', 'Gross_Weight', 'Tare_Weight'],
                'optional_columns': ['Net_Weight', 'Entry_Time', 'Exit_Time', 'Driver_Name'],
                'keywords': ['weight', 'vehicle', 'ticket', 'gross', 'tare'],
                'confidence_threshold': 0.7
            },
            'crush_status_data': {
                'required_columns': ['Timestamp', 'Status', 'Feed_Rate'],
                'optional_columns': ['Product_Rate', 'Power_Consumption', 'Operator'],
                'keywords': ['crush', 'status', 'rate', 'feed', 'product'],
                'confidence_threshold': 0.7
            }
        }
    
    def categorize_file(self, file_path: str) -> Dict[str, Any]:
        """
        Categorize uploaded file based on content analysis
        """
        try:
            # Read file to analyze structure
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path, nrows=100)  # Read first 100 rows for analysis
            else:
                return {
                    'predicted_category': 'unknown',
                    'confidence': 0.0,
                    'reason': 'Unsupported file format'
                }
            
            # Analyze columns and content
            column_names = [col.lower().strip() for col in df.columns]
            category_scores = {}
            
            # Score each schema type
            for schema_name, schema_info in self.schema_patterns.items():
                score = self._calculate_schema_score(column_names, df, schema_info)
                category_scores[schema_name] = score
            
            # Find best match
            best_category = max(category_scores, key=category_scores.get)
            best_score = category_scores[best_category]
            
            # Determine confidence
            if best_score >= self.schema_patterns[best_category]['confidence_threshold']:
                confidence = best_score
                category = best_category
            else:
                confidence = best_score
                category = 'unknown'
            
            return {
                'predicted_category': category,
                'confidence': confidence,
                'all_scores': category_scores,
                'column_analysis': {
                    'total_columns': len(df.columns),
                    'column_names': list(df.columns),
                    'data_types': df.dtypes.to_dict(),
                    'sample_data': df.head(3).to_dict('records')
                },
                'recommendations': self._generate_recommendations(category, column_names, df)
            }
            
        except Exception as e:
            logger.error(f"Error categorizing file {file_path}: {str(e)}")
            return {
                'predicted_category': 'unknown',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def _calculate_schema_score(self, column_names: List[str], df: pd.DataFrame, schema_info: Dict) -> float:
        """Calculate how well the file matches a schema"""
        score = 0.0
        
        # Check required columns
        required_cols = [col.lower() for col in schema_info['required_columns']]
        found_required = sum(1 for col in required_cols if any(col in name for name in column_names))
        required_score = found_required / len(required_cols) * 0.6
        
        # Check optional columns
        optional_cols = [col.lower() for col in schema_info['optional_columns']]
        found_optional = sum(1 for col in optional_cols if any(col in name for name in column_names))
        optional_score = found_optional / len(optional_cols) * 0.3
        
        # Check keyword matches
        keywords = schema_info['keywords']
        keyword_matches = sum(1 for keyword in keywords if any(keyword in name for name in column_names))
        keyword_score = keyword_matches / len(keywords) * 0.1
        
        score = required_score + optional_score + keyword_score
        return min(score, 1.0)
    
    def _generate_recommendations(self, category: str, column_names: List[str], df: pd.DataFrame) -> List[str]:
        """Generate recommendations for file improvement"""
        recommendations = []
        
        if category == 'unknown':
            recommendations.append("File structure doesn't match known schemas")
            recommendations.append("Consider using standard column names")
            recommendations.append("Check if file contains business data (sales, projects, expenses)")
        
        elif category in self.schema_patterns:
            schema_info = self.schema_patterns[category]
            missing_required = []
            
            for col in schema_info['required_columns']:
                if not any(col.lower() in name for name in column_names):
                    missing_required.append(col)
            
            if missing_required:
                recommendations.append(f"Missing required columns: {', '.join(missing_required)}")
            
            # Check data quality
            for col in df.columns:
                if df[col].isna().sum() > len(df) * 0.5:
                    recommendations.append(f"Column '{col}' has >50% missing values")
        
        return recommendations


class MenilinksDataValidator:
    """
    Advanced data validation system with anomaly detection and quality checks
    """
    
    def __init__(self):
        self.anomaly_thresholds = {
            'sales_data': {
                'quantity_outlier_threshold': 3.0,  # Z-score threshold
                'price_outlier_threshold': 3.0,
                'revenue_outlier_threshold': 3.0,
                'missing_data_threshold': 0.1,  # 10% missing data threshold
                'duplicate_threshold': 0.05  # 5% duplicate threshold
            },
            'project_data': {
                'duration_outlier_threshold': 3.0,
                'cost_outlier_threshold': 3.0,
                'load_count_outlier_threshold': 3.0,
                'missing_data_threshold': 0.1,
                'duplicate_threshold': 0.05
            },
            'expense_data': {
                'amount_outlier_threshold': 3.0,
                'missing_data_threshold': 0.05,
                'duplicate_threshold': 0.02
            }
        }
        
        self.validation_rules = {
            'sales_data': self._validate_sales_data,
            'project_data': self._validate_project_data,
            'expense_data': self._validate_expense_data,
            'weighbridge_data': self._validate_weighbridge_data,
            'crush_status_data': self._validate_crush_status_data
        }
    
    def process_file_with_categorization(self, file_path: str) -> Dict[str, Any]:
        """
        Process file with comprehensive validation and anomaly detection
        """
        try:
            # Read file
            df = pd.read_csv(file_path)
            
            # Categorize file
            categorizer = FileCategorizer()
            categorization = categorizer.categorize_file(file_path)
            predicted_category = categorization.get('predicted_category', 'unknown')
            
            # Validate data based on category
            validation_results = self._validate_dataframe(df, predicted_category)
            
            # Detect anomalies
            anomaly_results = self._detect_anomalies(df, predicted_category)
            
            # Calculate risk score
            risk_score = self._calculate_risk_score(validation_results, anomaly_results)
            
            # Generate summary
            summary = self._generate_summary(df, validation_results, anomaly_results, risk_score)
            
            return {
                'categorization': categorization,
                'validation': validation_results,
                'anomaly_detection': anomaly_results,
                'risk_score': risk_score,
                'summary': summary,
                'recommendations': self._generate_recommendations(validation_results, anomaly_results)
            }
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {str(e)}")
            return {
                'error': str(e),
                'validation': {'status': 'failed'},
                'anomaly_detection': {'anomalies_detected': 0, 'critical_anomalies': 0},
                'risk_score': 100.0
            }
    
    def _validate_dataframe(self, df: pd.DataFrame, category: str) -> Dict[str, Any]:
        """Validate dataframe based on category"""
        if category in self.validation_rules:
            return self.validation_rules[category](df)
        else:
            return self._validate_generic_data(df)
    
    def _validate_sales_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate sales data"""
        issues = []
        warnings = []
        
        # Check required columns
        required_cols = ['Sale_Date', 'Customer', 'Material_Status', 'Quantity_KG']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing required columns: {', '.join(missing_cols)}")
        
        # Validate data types and values
        if 'Quantity_KG' in df.columns:
            try:
                df['Quantity_KG'] = pd.to_numeric(df['Quantity_KG'], errors='coerce')
                if df['Quantity_KG'].isna().sum() > 0:
                    warnings.append("Non-numeric values found in Quantity_KG")
                if (df['Quantity_KG'] <= 0).sum() > 0:
                    warnings.append("Negative or zero quantities found")
            except:
                issues.append("Quantity_KG column contains invalid data")
        
        if 'Sale_Price_per_KG' in df.columns:
            try:
                df['Sale_Price_per_KG'] = pd.to_numeric(df['Sale_Price_per_KG'], errors='coerce')
                if (df['Sale_Price_per_KG'] <= 0).sum() > 0:
                    warnings.append("Invalid sale prices found")
            except:
                issues.append("Sale_Price_per_KG column contains invalid data")
        
        # Check for duplicates
        if df.duplicated().sum() > 0:
            warnings.append(f"Found {df.duplicated().sum()} duplicate rows")
        
        # Check for missing data
        missing_data = df.isna().sum()
        high_missing = missing_data[missing_data > len(df) * 0.1]
        if len(high_missing) > 0:
            warnings.append(f"High missing data in columns: {', '.join(high_missing.index)}")
        
        return {
            'status': 'passed' if len(issues) == 0 else 'failed',
            'issues': issues,
            'warnings': warnings,
            'data_quality_score': max(0, 100 - len(issues) * 20 - len(warnings) * 5)
        }
    
    def _validate_project_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate project data"""
        issues = []
        warnings = []
        
        # Check required columns
        required_cols = ['Project_ID', 'Task_Type', 'Load_Count', 'Duration_Days']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing required columns: {', '.join(missing_cols)}")
        
        # Validate data types
        if 'Duration_Days' in df.columns:
            try:
                df['Duration_Days'] = pd.to_numeric(df['Duration_Days'], errors='coerce')
                if (df['Duration_Days'] <= 0).sum() > 0:
                    warnings.append("Invalid duration values found")
            except:
                issues.append("Duration_Days column contains invalid data")
        
        if 'Load_Count' in df.columns:
            try:
                df['Load_Count'] = pd.to_numeric(df['Load_Count'], errors='coerce')
                if (df['Load_Count'] <= 0).sum() > 0:
                    warnings.append("Invalid load count values found")
            except:
                issues.append("Load_Count column contains invalid data")
        
        return {
            'status': 'passed' if len(issues) == 0 else 'failed',
            'issues': issues,
            'warnings': warnings,
            'data_quality_score': max(0, 100 - len(issues) * 20 - len(warnings) * 5)
        }
    
    def _validate_expense_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate expense data"""
        issues = []
        warnings = []
        
        # Check required columns
        required_cols = ['Expense_Date', 'Category', 'Amount_ZAR']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing required columns: {', '.join(missing_cols)}")
        
        # Validate amounts
        if 'Amount_ZAR' in df.columns:
            try:
                df['Amount_ZAR'] = pd.to_numeric(df['Amount_ZAR'], errors='coerce')
                if (df['Amount_ZAR'] <= 0).sum() > 0:
                    warnings.append("Invalid expense amounts found")
            except:
                issues.append("Amount_ZAR column contains invalid data")
        
        return {
            'status': 'passed' if len(issues) == 0 else 'failed',
            'issues': issues,
            'warnings': warnings,
            'data_quality_score': max(0, 100 - len(issues) * 20 - len(warnings) * 5)
        }
    
    def _validate_weighbridge_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate weighbridge data"""
        issues = []
        warnings = []
        
        # Check required columns
        required_cols = ['Ticket_Number', 'Vehicle_Registration', 'Gross_Weight', 'Tare_Weight']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing required columns: {', '.join(missing_cols)}")
        
        return {
            'status': 'passed' if len(issues) == 0 else 'failed',
            'issues': issues,
            'warnings': warnings,
            'data_quality_score': max(0, 100 - len(issues) * 20 - len(warnings) * 5)
        }
    
    def _validate_crush_status_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate crush status data"""
        issues = []
        warnings = []
        
        # Check required columns
        required_cols = ['Timestamp', 'Status', 'Feed_Rate']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            issues.append(f"Missing required columns: {', '.join(missing_cols)}")
        
        return {
            'status': 'passed' if len(issues) == 0 else 'failed',
            'issues': issues,
            'warnings': warnings,
            'data_quality_score': max(0, 100 - len(issues) * 20 - len(warnings) * 5)
        }
    
    def _validate_generic_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate generic data"""
        issues = []
        warnings = []
        
        # Check for completely empty dataframe
        if len(df) == 0:
            issues.append("File is empty")
            return {
                'status': 'failed',
                'issues': issues,
                'warnings': warnings,
                'data_quality_score': 0
            }
        
        # Check for missing data
        missing_data = df.isna().sum()
        high_missing = missing_data[missing_data > len(df) * 0.5]
        if len(high_missing) > 0:
            issues.append(f"Too much missing data in columns: {', '.join(high_missing.index)}")
        
        # Check for duplicates
        if df.duplicated().sum() > len(df) * 0.1:
            warnings.append(f"High number of duplicates: {df.duplicated().sum()}")
        
        return {
            'status': 'passed' if len(issues) == 0 else 'failed',
            'issues': issues,
            'warnings': warnings,
            'data_quality_score': max(0, 100 - len(issues) * 20 - len(warnings) * 5)
        }
    
    def _detect_anomalies(self, df: pd.DataFrame, category: str) -> Dict[str, Any]:
        """Detect anomalies in the data"""
        anomalies_detected = 0
        critical_anomalies = 0
        anomaly_details = []
        
        if category not in self.anomaly_thresholds:
            return {
                'anomalies_detected': 0,
                'critical_anomalies': 0,
                'anomaly_details': [],
                'processing_time': 0.0
            }
        
        thresholds = self.anomaly_thresholds[category]
        
        # Detect outliers in numeric columns
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_columns:
            if col in df.columns:
                try:
                    # Calculate Z-scores
                    z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                    
                    # Find outliers
                    outlier_threshold = 3.0  # Default threshold
                    if f"{col.lower()}_outlier_threshold" in str(thresholds):
                        outlier_threshold = thresholds.get(f"{col.lower()}_outlier_threshold", 3.0)
                    
                    outliers = z_scores > outlier_threshold
                    outlier_count = outliers.sum()
                    
                    if outlier_count > 0:
                        anomalies_detected += outlier_count
                        if outlier_count > len(df) * 0.05:  # More than 5% outliers is critical
                            critical_anomalies += outlier_count
                        
                        anomaly_details.append({
                            'column': col,
                            'type': 'outlier',
                            'count': outlier_count,
                            'percentage': (outlier_count / len(df)) * 100,
                            'severity': 'critical' if outlier_count > len(df) * 0.05 else 'warning'
                        })
                
                except Exception as e:
                    logger.warning(f"Error detecting outliers in column {col}: {str(e)}")
        
        # Detect missing data anomalies
        missing_threshold = thresholds.get('missing_data_threshold', 0.1)
        for col in df.columns:
            missing_count = df[col].isna().sum()
            missing_percentage = missing_count / len(df)
            
            if missing_percentage > missing_threshold:
                anomalies_detected += missing_count
                if missing_percentage > 0.3:  # More than 30% missing is critical
                    critical_anomalies += missing_count
                
                anomaly_details.append({
                    'column': col,
                    'type': 'missing_data',
                    'count': missing_count,
                    'percentage': missing_percentage * 100,
                    'severity': 'critical' if missing_percentage > 0.3 else 'warning'
                })
        
        return {
            'anomalies_detected': anomalies_detected,
            'critical_anomalies': critical_anomalies,
            'anomaly_details': anomaly_details,
            'processing_time': 0.1  # Simulated processing time
        }
    
    def _calculate_risk_score(self, validation_results: Dict, anomaly_results: Dict) -> float:
        """Calculate overall risk score (0-100)"""
        risk_score = 0.0
        
        # Validation issues contribute to risk
        if validation_results.get('status') == 'failed':
            risk_score += 30.0
        
        risk_score += len(validation_results.get('issues', [])) * 10.0
        risk_score += len(validation_results.get('warnings', [])) * 5.0
        
        # Anomalies contribute to risk
        critical_anomalies = anomaly_results.get('critical_anomalies', 0)
        total_anomalies = anomaly_results.get('anomalies_detected', 0)
        
        if critical_anomalies > 0:
            risk_score += 40.0
        
        risk_score += min(20.0, total_anomalies * 2.0)
        
        # Data quality score affects risk
        quality_score = validation_results.get('data_quality_score', 100)
        risk_score += (100 - quality_score) * 0.3
        
        return min(100.0, risk_score)
    
    def _generate_summary(self, df: pd.DataFrame, validation_results: Dict, anomaly_results: Dict, risk_score: float) -> Dict[str, Any]:
        """Generate processing summary"""
        return {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'data_quality_score': validation_results.get('data_quality_score', 0),
            'validation_status': validation_results.get('status', 'unknown'),
            'anomalies_detected': anomaly_results.get('anomalies_detected', 0),
            'critical_anomalies': anomaly_results.get('critical_anomalies', 0),
            'risk_score': risk_score,
            'risk_level': self._get_risk_level(risk_score),
            'processing_timestamp': datetime.now().isoformat()
        }
    
    def _get_risk_level(self, risk_score: float) -> str:
        """Get risk level based on score"""
        if risk_score >= 80:
            return 'critical'
        elif risk_score >= 60:
            return 'high'
        elif risk_score >= 40:
            return 'medium'
        elif risk_score >= 20:
            return 'low'
        else:
            return 'minimal'
    
    def _generate_recommendations(self, validation_results: Dict, anomaly_results: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        # Validation recommendations
        if validation_results.get('status') == 'failed':
            recommendations.append("Fix validation issues before processing")
        
        issues = validation_results.get('issues', [])
        for issue in issues:
            recommendations.append(f"Address issue: {issue}")
        
        # Anomaly recommendations
        critical_anomalies = anomaly_results.get('critical_anomalies', 0)
        if critical_anomalies > 0:
            recommendations.append("Review and clean critical anomalies before upload")
        
        anomaly_details = anomaly_results.get('anomaly_details', [])
        for anomaly in anomaly_details:
            if anomaly['severity'] == 'critical':
                recommendations.append(f"Critical anomaly in {anomaly['column']}: {anomaly['type']}")
        
        return recommendations
    
    def save_to_django_backend(self, df: pd.DataFrame, schema_type: str, user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Save validated data to Django backend
        This is a placeholder for integration with Django models
        """
        try:
            # This would integrate with actual Django models
            # For now, return a success response
            
            return {
                'status': 'success',
                'records_saved': len(df),
                'schema_type': schema_type,
                'user_id': user_id,
                'saved_at': datetime.now().isoformat(),
                'message': f'Successfully saved {len(df)} records to {schema_type} table'
            }
            
        except Exception as e:
            logger.error(f"Error saving to Django backend: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'records_saved': 0
            }

