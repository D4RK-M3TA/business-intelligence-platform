"""
Enhanced Data Validation System
Comprehensive validation for all data inputs with security focus
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from django.core.exceptions import ValidationError
from django.core.validators import validate_email, URLValidator
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError as DRFValidationError
from .validation import SecurityValidator, DataQualityValidator, BusinessRuleValidator
from .audit import AuditLogger
import re
import json

logger = logging.getLogger(__name__)


class EnhancedDataValidator:
    """
    Enhanced data validation with security and quality checks
    """
    
    def __init__(self, user=None, request=None):
        self.user = user
        self.request = request
        self.validation_errors = []
        self.validation_warnings = []
        self.security_issues = []
    
    def validate_file_upload(self, file, schema_type='sales'):
        """
        Comprehensive file upload validation
        """
        try:
            # Security validation
            SecurityValidator.validate_file_upload(file)
            
            # File type validation
            if not self._validate_file_type(file):
                return False
            
            # File size validation
            if not self._validate_file_size(file):
                return False
            
            # Content validation
            if not self._validate_file_content(file, schema_type):
                return False
            
            # Log successful validation
            AuditLogger.log_event(
                'file_upload_validation',
                f'File validation successful: {file.name}',
                user=self.user,
                request=self.request,
                resource=file.name,
                risk_level='low'
            )
            
            return True
            
        except Exception as e:
            # Log validation failure
            AuditLogger.log_security_incident(
                'file_upload_abuse',
                f'File validation failed: {str(e)}',
                request=self.request,
                user=self.user,
                severity='medium'
            )
            self.validation_errors.append(str(e))
            return False
    
    def validate_data_frame(self, df, schema_type='sales'):
        """
        Validate pandas DataFrame
        """
        try:
            # Basic structure validation
            if not self._validate_dataframe_structure(df, schema_type):
                return False
            
            # Data type validation
            if not self._validate_data_types(df, schema_type):
                return False
            
            # Business rule validation
            if not self._validate_business_rules(df, schema_type):
                return False
            
            # Security validation
            if not self._validate_data_security(df):
                return False
            
            # Anomaly detection
            if not self._check_for_anomalies(df):
                return False
            
            # Data quality validation
            if not self._validate_data_quality(df):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"DataFrame validation failed: {e}")
            self.validation_errors.append(str(e))
            return False
    
    def _validate_file_type(self, file):
        """
        Validate file type
        """
        allowed_extensions = ['.csv', '.xlsx', '.xls', '.json', '.txt']
        file_extension = file.name.lower().split('.')[-1]
        
        if f'.{file_extension}' not in allowed_extensions:
            self.validation_errors.append(f'File type not allowed. Allowed types: {", ".join(allowed_extensions)}')
            return False
        
        return True
    
    def _validate_file_size(self, file):
        """
        Validate file size
        """
        max_size = 10 * 1024 * 1024  # 10MB
        if file.size > max_size:
            self.validation_errors.append('File size too large. Maximum size is 10MB.')
            return False
        
        return True
    
    def _validate_file_content(self, file, schema_type):
        """
        Validate file content
        """
        try:
            # Block known anomaly/diagnostic files by name unless explicitly allowed
            lower_name = file.name.lower()
            anomaly_name_markers = ['anomaly', 'anomalies', 'outlier', 'blocked']
            if any(marker in lower_name for marker in anomaly_name_markers):
                self.validation_errors.append(
                    'File name indicates anomaly/diagnostics data. Please upload via the Diagnostics/Anomalies module.'
                )
                return False
            
            # Read file based on type
            if file.name.endswith('.csv'):
                df = pd.read_csv(file, nrows=5)  # Read first 5 rows
            elif file.name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file, nrows=5)
            elif file.name.endswith('.json'):
                with file.open('r') as f:
                    json.load(f)  # Validate JSON
                return True
            else:
                return True
            
            # Validate DataFrame structure
            if not self._validate_dataframe_structure(df, schema_type):
                return False
            
            # Quick anomaly check on the sample
            if not self._check_for_anomalies(df):
                return False
            
            return True
            
        except Exception as e:
            self.validation_errors.append(f'Invalid file content: {str(e)}')
            return False
    
    def _validate_dataframe_structure(self, df, schema_type):
        """
        Validate DataFrame structure
        """
        # Define required columns for each schema
        schema_requirements = {
            'sales': ['Sale_ID', 'Sale_Date', 'Customer', 'Quantity_tonnes', 'Sale_Price_ZAR_per_tonne'],
            'expenses': ['Expense_ID', 'Expense_Date', 'Category', 'Amount_ZAR'],
            'projects': ['Project_ID', 'Project_Name', 'Start_Date', 'End_Date', 'Budget_ZAR'],
        }
        
        required_columns = schema_requirements.get(schema_type, [])
        missing_columns = set(required_columns) - set(df.columns)
        
        if missing_columns:
            self.validation_errors.append(f'Missing required columns: {", ".join(missing_columns)}')
            return False
        
        return True

    def _check_for_anomalies(self, df: pd.DataFrame) -> bool:
        """Reject obvious anomaly/diagnostics datasets at upload time.
        Rules:
        - Column names containing anomaly markers (anomaly, is_anomaly, outlier, blocked)
        - Presence of boolean/flag columns with any True value suggests pre-computed anomalies
        - Basic sanity checks for schemas (negative budgets/amounts, end_date before start_date)
        """
        try:
            col_names = [c.lower() for c in df.columns]
            markers = ['anomaly', 'is_anomaly', 'outlier', 'blocked']
            if any(any(m in c for m in markers) for c in col_names):
                self.validation_errors.append(
                    'Detected anomaly indicator columns in file. Upload anomaly outputs to Diagnostics/Anomalies, not data ingestion.'
                )
                return False
            
            # Flag columns containing boolean indicators
            for c in df.columns:
                series = df[c]
                if series.dtype == bool and series.any():
                    self.validation_errors.append(
                        f'Detected anomaly/flag column {c} with positive flags. Please remove anomaly flags before ingestion.'
                    )
                    return False
            
            # Basic cross-field sanity checks
            normalized = {c.lower(): c for c in df.columns}
            # Negative budgets/amounts should not exist
            for key in ['budget_zar', 'amount_zar', 'cost_zar', 'revenue_zar', 'estimated_cost_zar', 'actual_cost_zar']:
                if key in normalized:
                    s = pd.to_numeric(df[normalized[key]], errors='coerce')
                    if (s < 0).any():
                        self.validation_errors.append(f'Negative values found in {normalized[key]} — data appears invalid/anomalous')
                        return False
            # Date ordering
            if 'start_date' in normalized and 'end_date' in normalized:
                sd = pd.to_datetime(df[normalized['start_date']], errors='coerce')
                ed = pd.to_datetime(df[normalized['end_date']], errors='coerce')
                if (ed < sd).any():
                    self.validation_errors.append('End_Date is earlier than Start_Date for some rows — data appears invalid')
                    return False
            
            return True
        except Exception as e:
            # If anomaly checks fail unexpectedly, block upload for safety
            self.validation_errors.append(f'Anomaly validation failed: {e}')
            return False
    
    def _validate_data_types(self, df, schema_type):
        """
        Validate data types
        """
        type_requirements = {
            'sales': {
                'Sale_ID': 'object',
                'Sale_Date': 'datetime64[ns]',
                'Quantity_tonnes': 'float64',
                'Sale_Price_ZAR_per_tonne': 'float64',
            },
            'expenses': {
                'Expense_ID': 'object',
                'Expense_Date': 'datetime64[ns]',
                'Amount_ZAR': 'float64',
            },
        }
        
        type_map = type_requirements.get(schema_type, {})
        
        for column, expected_type in type_map.items():
            if column in df.columns:
                try:
                    if expected_type == 'datetime64[ns]':
                        pd.to_datetime(df[column])
                    elif expected_type == 'float64':
                        pd.to_numeric(df[column], errors='raise')
                except Exception as e:
                    self.validation_errors.append(f'Invalid data type in column {column}: {str(e)}')
                    return False
        
        return True
    
    def _validate_business_rules(self, df, schema_type):
        """
        Validate business rules
        """
        if schema_type == 'sales':
            return self._validate_sales_business_rules(df)
        elif schema_type == 'expenses':
            return self._validate_expenses_business_rules(df)
        
        return True
    
    def _validate_sales_business_rules(self, df):
        """
        Validate sales data business rules
        """
        # Validate quantity
        if 'Quantity_tonnes' in df.columns:
            invalid_quantities = df[df['Quantity_tonnes'] <= 0]
            if not invalid_quantities.empty:
                self.validation_errors.append('Quantity must be greater than 0')
                return False
            
            large_quantities = df[df['Quantity_tonnes'] > 10000]
            if not large_quantities.empty:
                self.validation_warnings.append('Some quantities are very large (>10,000 tonnes)')
        
        # Validate price
        if 'Sale_Price_ZAR_per_tonne' in df.columns:
            invalid_prices = df[df['Sale_Price_ZAR_per_tonne'] <= 0]
            if not invalid_prices.empty:
                self.validation_errors.append('Price must be greater than 0')
                return False
            
            high_prices = df[df['Sale_Price_ZAR_per_tonne'] > 50000]
            if not high_prices.empty:
                self.validation_warnings.append('Some prices are very high (>ZAR 50,000 per tonne)')
        
        # Validate date
        if 'Sale_Date' in df.columns:
            try:
                sale_dates = pd.to_datetime(df['Sale_Date'])
                future_dates = sale_dates > datetime.now()
                if future_dates.any():
                    self.validation_errors.append('Sale dates cannot be in the future')
                    return False
                
                old_dates = sale_dates < datetime(2020, 1, 1)
                if old_dates.any():
                    self.validation_warnings.append('Some sale dates are very old (before 2020)')
            except Exception as e:
                self.validation_errors.append(f'Invalid date format: {str(e)}')
                return False
        
        return True
    
    def _validate_expenses_business_rules(self, df):
        """
        Validate expenses data business rules
        """
        # Validate amount
        if 'Amount_ZAR' in df.columns:
            invalid_amounts = df[df['Amount_ZAR'] <= 0]
            if not invalid_amounts.empty:
                self.validation_errors.append('Amount must be greater than 0')
                return False
            
            large_amounts = df[df['Amount_ZAR'] > 1000000]
            if not large_amounts.empty:
                self.validation_warnings.append('Some amounts are very large (>ZAR 1,000,000)')
        
        # Validate category
        if 'Category' in df.columns:
            valid_categories = ['Labor', 'Maintenance', 'Material', 'Transport', 'Utilities', 'Other']
            invalid_categories = df[~df['Category'].isin(valid_categories)]
            if not invalid_categories.empty:
                self.validation_errors.append(f'Invalid categories found. Valid categories: {", ".join(valid_categories)}')
                return False
        
        return True
    
    def _validate_data_security(self, df):
        """
        Validate data for security issues
        """
        # Check for potential SQL injection patterns
        for column in df.columns:
            if df[column].dtype == 'object':
                for value in df[column].dropna():
                    try:
                        SecurityValidator.validate_no_sql_injection(str(value))
                        SecurityValidator.validate_no_xss(str(value))
                    except ValidationError as e:
                        self.security_issues.append(f'Security issue in {column}: {str(e)}')
                        return False
        
        return True
    
    def _validate_data_quality(self, df):
        """
        Validate data quality
        """
        # Check for duplicate rows
        duplicates = df.duplicated().sum()
        if duplicates > 0:
            self.validation_warnings.append(f'{duplicates} duplicate rows found')
        
        # Check for missing values in required fields
        required_fields = ['ID'] if 'ID' in df.columns else df.columns[:1]
        for field in required_fields:
            if field in df.columns:
                missing_count = df[field].isnull().sum()
                if missing_count > 0:
                    self.validation_errors.append(f'Missing values in required field {field}: {missing_count} rows')
                    return False
        
        # Check for data consistency
        for column in df.columns:
            if df[column].dtype == 'object':
                # Check for mixed data types
                non_null_values = df[column].dropna()
                if len(non_null_values) > 0:
                    first_type = type(non_null_values.iloc[0])
                    inconsistent_types = non_null_values.apply(lambda x: type(x) != first_type).sum()
                    if inconsistent_types > 0:
                        self.validation_warnings.append(f'Inconsistent data types in column {column}: {inconsistent_types} rows')
        
        return True
    
    def get_validation_summary(self):
        """
        Get validation summary
        """
        return {
            'is_valid': len(self.validation_errors) == 0,
            'errors': self.validation_errors,
            'warnings': self.validation_warnings,
            'security_issues': self.security_issues,
            'total_issues': len(self.validation_errors) + len(self.validation_warnings) + len(self.security_issues)
        }


class RealTimeDataValidator:
    """
    Real-time data validation for streaming data
    """
    
    def __init__(self):
        self.validator = EnhancedDataValidator()
    
    def validate_streaming_data(self, data_point, schema_type='sales'):
        """
        Validate individual data point
        """
        try:
            # Convert to DataFrame for validation
            df = pd.DataFrame([data_point])
            
            # Validate the data point
            is_valid = self.validator.validate_data_frame(df, schema_type)
            
            return {
                'is_valid': is_valid,
                'summary': self.validator.get_validation_summary()
            }
            
        except Exception as e:
            logger.error(f"Streaming data validation failed: {e}")
            return {
                'is_valid': False,
                'error': str(e)
            }
    
    def validate_batch_data(self, data_batch, schema_type='sales'):
        """
        Validate batch of data points
        """
        try:
            # Convert to DataFrame
            df = pd.DataFrame(data_batch)
            
            # Validate the batch
            is_valid = self.validator.validate_data_frame(df, schema_type)
            
            return {
                'is_valid': is_valid,
                'summary': self.validator.get_validation_summary(),
                'batch_size': len(data_batch)
            }
            
        except Exception as e:
            logger.error(f"Batch data validation failed: {e}")
            return {
                'is_valid': False,
                'error': str(e)
            }
































