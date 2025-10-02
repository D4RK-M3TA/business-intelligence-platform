"""
Enhanced Input Validation and Data Quality System
Comprehensive validation for all data inputs and API endpoints
"""

import re
import json
import logging
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from django.core.exceptions import ValidationError
from django.core.validators import validate_email, URLValidator
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError as DRFValidationError
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class SecurityValidator:
    """
    Security-focused input validation
    """
    
    @staticmethod
    def validate_no_sql_injection(value):
        """
        Validate against SQL injection attempts
        """
        if not value:
            return True
        
        sql_patterns = [
            r'(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)',
            r'(\b(OR|AND)\s+\d+\s*=\s*\d+)',
            r'(\-\-|\#|\/\*|\*\/)',
            r'(\b(SCRIPT|JAVASCRIPT|VBSCRIPT)\b)',
        ]
        
        for pattern in sql_patterns:
            if re.search(pattern, str(value), re.IGNORECASE):
                raise ValidationError(_('Invalid input detected'))
        
        return True
    
    @staticmethod
    def validate_no_xss(value):
        """
        Validate against XSS attempts
        """
        if not value:
            return True
        
        xss_patterns = [
            r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>',
            r'javascript:',
            r'vbscript:',
            r'onload\s*=',
            r'onerror\s*=',
            r'onclick\s*=',
        ]
        
        for pattern in xss_patterns:
            if re.search(pattern, str(value), re.IGNORECASE):
                raise ValidationError(_('Invalid input detected'))
        
        return True
    
    @staticmethod
    def validate_file_upload(file):
        """
        Validate uploaded files for security
        """
        if not file:
            return True
        
        # Check file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if file.size > max_size:
            raise ValidationError(_('File size too large. Maximum size is 10MB.'))
        
        # Check file extension
        allowed_extensions = ['.csv', '.xlsx', '.xls', '.json', '.txt']
        file_extension = file.name.lower().split('.')[-1]
        if f'.{file_extension}' not in allowed_extensions:
            raise ValidationError(_('File type not allowed. Allowed types: CSV, Excel, JSON, TXT'))
        
        # Check for malicious content in filename
        dangerous_chars = ['..', '/', '\\', '<', '>', ':', '"', '|', '?', '*']
        for char in dangerous_chars:
            if char in file.name:
                raise ValidationError(_('Invalid characters in filename'))
        
        return True


class DataQualityValidator:
    """
    Data quality validation for business data
    """
    
    @staticmethod
    def validate_financial_amount(value):
        """
        Validate financial amounts
        """
        if value is None:
            return True
        
        try:
            amount = Decimal(str(value))
            if amount < 0:
                raise ValidationError(_('Amount cannot be negative'))
            if amount > Decimal('999999999.99'):
                raise ValidationError(_('Amount too large'))
        except (InvalidOperation, ValueError):
            raise ValidationError(_('Invalid amount format'))
        
        return True
    
    @staticmethod
    def validate_date_range(start_date, end_date):
        """
        Validate date range
        """
        if not start_date or not end_date:
            return True
        
        if isinstance(start_date, str):
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
        if isinstance(end_date, str):
            end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        if start_date > end_date:
            raise ValidationError(_('Start date cannot be after end date'))
        
        # Check if date range is not too large (max 5 years)
        if (end_date - start_date).days > 1825:
            raise ValidationError(_('Date range cannot exceed 5 years'))
        
        return True
    
    @staticmethod
    def validate_percentage(value):
        """
        Validate percentage values
        """
        if value is None:
            return True
        
        try:
            percentage = float(value)
            if percentage < 0 or percentage > 100:
                raise ValidationError(_('Percentage must be between 0 and 100'))
        except (ValueError, TypeError):
            raise ValidationError(_('Invalid percentage format'))
        
        return True
    
    @staticmethod
    def validate_quantity(value):
        """
        Validate quantity values
        """
        if value is None:
            return True
        
        try:
            quantity = float(value)
            if quantity < 0:
                raise ValidationError(_('Quantity cannot be negative'))
            if quantity > 1000000:
                raise ValidationError(_('Quantity too large'))
        except (ValueError, TypeError):
            raise ValidationError(_('Invalid quantity format'))
        
        return True


class BusinessRuleValidator:
    """
    Business-specific validation rules
    """
    
    @staticmethod
    def validate_sales_data(data):
        """
        Validate sales data according to business rules
        """
        errors = []
        
        # Validate required fields
        required_fields = ['Sale_ID', 'Sale_Date', 'Customer', 'Quantity_tonnes', 'Sale_Price_ZAR_per_tonne']
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f'Required field missing: {field}')
        
        # Validate quantity
        if 'Quantity_tonnes' in data:
            try:
                quantity = float(data['Quantity_tonnes'])
                if quantity <= 0:
                    errors.append('Quantity must be greater than 0')
                if quantity > 10000:
                    errors.append('Quantity too large (max 10,000 tonnes)')
            except (ValueError, TypeError):
                errors.append('Invalid quantity format')
        
        # Validate price
        if 'Sale_Price_ZAR_per_tonne' in data:
            try:
                price = float(data['Sale_Price_ZAR_per_tonne'])
                if price <= 0:
                    errors.append('Price must be greater than 0')
                if price > 50000:
                    errors.append('Price too high (max ZAR 50,000 per tonne)')
            except (ValueError, TypeError):
                errors.append('Invalid price format')
        
        # Validate date
        if 'Sale_Date' in data:
            try:
                sale_date = datetime.strptime(data['Sale_Date'], '%Y-%m-%d').date()
                if sale_date > date.today():
                    errors.append('Sale date cannot be in the future')
                if sale_date < date(2020, 1, 1):
                    errors.append('Sale date too old (min 2020)')
            except ValueError:
                errors.append('Invalid date format (use YYYY-MM-DD)')
        
        if errors:
            raise ValidationError(errors)
        
        return True
    
    @staticmethod
    def validate_expense_data(data):
        """
        Validate expense data according to business rules
        """
        errors = []
        
        # Validate required fields
        required_fields = ['Expense_ID', 'Expense_Date', 'Category', 'Amount_ZAR']
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f'Required field missing: {field}')
        
        # Validate amount
        if 'Amount_ZAR' in data:
            try:
                amount = float(data['Amount_ZAR'])
                if amount <= 0:
                    errors.append('Amount must be greater than 0')
                if amount > 1000000:
                    errors.append('Amount too large (max ZAR 1,000,000)')
            except (ValueError, TypeError):
                errors.append('Invalid amount format')
        
        # Validate category
        valid_categories = ['Labor', 'Maintenance', 'Material', 'Transport', 'Utilities', 'Other']
        if 'Category' in data and data['Category'] not in valid_categories:
            errors.append(f'Invalid category. Must be one of: {", ".join(valid_categories)}')
        
        if errors:
            raise ValidationError(errors)
        
        return True


class APIValidationMixin:
    """
    Mixin for API view validation
    """
    
    def validate_request_data(self, data, required_fields=None, optional_fields=None):
        """
        Validate request data
        """
        errors = []
        
        # Check required fields
        if required_fields:
            for field in required_fields:
                if field not in data or not data[field]:
                    errors.append(f'Required field missing: {field}')
        
        # Validate field types and formats
        for field, value in data.items():
            if value is None:
                continue
            
            # Security validation
            try:
                SecurityValidator.validate_no_sql_injection(value)
                SecurityValidator.validate_no_xss(value)
            except ValidationError as e:
                errors.append(f'Security validation failed for {field}: {e.message}')
            
            # Type-specific validation
            if field.endswith('_amount') or field.endswith('_price'):
                try:
                    DataQualityValidator.validate_financial_amount(value)
                except ValidationError as e:
                    errors.append(f'Invalid {field}: {e.message}')
            
            elif field.endswith('_percentage'):
                try:
                    DataQualityValidator.validate_percentage(value)
                except ValidationError as e:
                    errors.append(f'Invalid {field}: {e.message}')
            
            elif field.endswith('_quantity'):
                try:
                    DataQualityValidator.validate_quantity(value)
                except ValidationError as e:
                    errors.append(f'Invalid {field}: {e.message}')
        
        if errors:
            raise DRFValidationError(errors)
        
        return True


class DataIntegrityValidator:
    """
    Data integrity validation for uploaded files
    """
    
    @staticmethod
    def validate_csv_structure(file_path, expected_columns):
        """
        Validate CSV file structure
        """
        try:
            df = pd.read_csv(file_path, nrows=0)  # Read only headers
            missing_columns = set(expected_columns) - set(df.columns)
            extra_columns = set(df.columns) - set(expected_columns)
            
            errors = []
            if missing_columns:
                errors.append(f'Missing required columns: {", ".join(missing_columns)}')
            if extra_columns:
                errors.append(f'Unexpected columns: {", ".join(extra_columns)}')
            
            if errors:
                raise ValidationError(errors)
            
            return True
            
        except Exception as e:
            raise ValidationError(f'Failed to read CSV file: {str(e)}')
    
    @staticmethod
    def validate_data_consistency(df, business_rules):
        """
        Validate data consistency across rows
        """
        errors = []
        
        # Check for duplicate IDs
        if 'ID' in df.columns:
            duplicates = df[df.duplicated(subset=['ID'], keep=False)]
            if not duplicates.empty:
                errors.append(f'Duplicate IDs found: {len(duplicates)} rows')
        
        # Check for null values in required fields
        required_fields = business_rules.get('required_fields', [])
        for field in required_fields:
            if field in df.columns:
                null_count = df[field].isnull().sum()
                if null_count > 0:
                    errors.append(f'Null values in required field {field}: {null_count} rows')
        
        # Check for data type consistency
        for column in df.columns:
            if df[column].dtype == 'object':
                # Check for mixed data types
                non_null_values = df[column].dropna()
                if len(non_null_values) > 0:
                    first_type = type(non_null_values.iloc[0])
                    inconsistent_types = non_null_values.apply(lambda x: type(x) != first_type).sum()
                    if inconsistent_types > 0:
                        errors.append(f'Inconsistent data types in column {column}: {inconsistent_types} rows')
        
        if errors:
            raise ValidationError(errors)
        
        return True
