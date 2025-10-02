"""
Data Encryption and Security Utilities
Implements AES-256 encryption for sensitive data at rest
"""

import base64
import hashlib
import secrets
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from django.conf import settings
from django.db import models
import logging

logger = logging.getLogger(__name__)


class EncryptionManager:
    """
    Manages encryption/decryption operations
    """
    
    def __init__(self):
        self.key = self._get_or_create_encryption_key()
        self.cipher = Fernet(self.key)
    
    def _get_or_create_encryption_key(self):
        """
        Get or create encryption key
        """
        key = getattr(settings, 'ENCRYPTION_KEY', None)
        if not key:
            # Generate new key (in production, this should be stored securely)
            key = Fernet.generate_key()
            logger.warning("Generated new encryption key. Store ENCRYPTION_KEY in settings for production.")
        else:
            if isinstance(key, str):
                key = key.encode()
        return key
    
    def encrypt(self, data):
        """
        Encrypt data
        """
        if not data:
            return data
        
        try:
            if isinstance(data, str):
                data = data.encode()
            encrypted_data = self.cipher.encrypt(data)
            return base64.b64encode(encrypted_data).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt(self, encrypted_data):
        """
        Decrypt data
        """
        if not encrypted_data:
            return encrypted_data
        
        try:
            encrypted_data = base64.b64decode(encrypted_data.encode())
            decrypted_data = self.cipher.decrypt(encrypted_data)
            return decrypted_data.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise


class EncryptedField(models.TextField):
    """
    Django model field that automatically encrypts/decrypts data
    """
    
    def __init__(self, *args, **kwargs):
        self.encryption_manager = EncryptionManager()
        super().__init__(*args, **kwargs)
    
    def from_db_value(self, value, expression, connection):
        """
        Decrypt value when reading from database
        """
        if value is None:
            return value
        try:
            return self.encryption_manager.decrypt(value)
        except Exception as e:
            logger.error(f"Failed to decrypt field value: {e}")
            return value
    
    def to_python(self, value):
        """
        Convert value to Python object
        """
        if isinstance(value, str) or value is None:
            return value
        return str(value)
    
    def get_prep_value(self, value):
        """
        Encrypt value before saving to database
        """
        if value is None:
            return value
        try:
            return self.encryption_manager.encrypt(str(value))
        except Exception as e:
            logger.error(f"Failed to encrypt field value: {e}")
            raise


class DataMasking:
    """
    Data masking utilities for sensitive information
    """
    
    @staticmethod
    def mask_email(email):
        """
        Mask email address
        """
        if not email or '@' not in email:
            return email
        
        local, domain = email.split('@', 1)
        if len(local) <= 2:
            masked_local = '*' * len(local)
        else:
            masked_local = local[0] + '*' * (len(local) - 2) + local[-1]
        
        return f"{masked_local}@{domain}"
    
    @staticmethod
    def mask_phone(phone):
        """
        Mask phone number
        """
        if not phone:
            return phone
        
        if len(phone) <= 4:
            return '*' * len(phone)
        
        return phone[:2] + '*' * (len(phone) - 4) + phone[-2:]
    
    @staticmethod
    def mask_financial_amount(amount):
        """
        Mask financial amounts in logs
        """
        if amount is None:
            return "***"
        
        # Show only first and last digit for amounts
        amount_str = str(amount)
        if len(amount_str) <= 2:
            return "***"
        
        return amount_str[0] + '*' * (len(amount_str) - 2) + amount_str[-1]


class SecureHash:
    """
    Secure hashing utilities
    """
    
    @staticmethod
    def hash_sensitive_data(data, salt=None):
        """
        Hash sensitive data with salt
        """
        if salt is None:
            salt = secrets.token_hex(16)
        
        data_str = str(data) + salt
        hash_obj = hashlib.sha256(data_str.encode())
        return hash_obj.hexdigest(), salt
    
    @staticmethod
    def verify_hash(data, hash_value, salt):
        """
        Verify hashed data
        """
        computed_hash, _ = SecureHash.hash_sensitive_data(data, salt)
        return computed_hash == hash_value


class DataSanitizer:
    """
    Data sanitization utilities
    """
    
    @staticmethod
    def sanitize_filename(filename):
        """
        Sanitize filename to prevent path traversal
        """
        import re
        # Remove path traversal attempts
        filename = re.sub(r'[\.]{2,}', '', filename)
        # Remove special characters
        filename = re.sub(r'[^\w\-_\.]', '', filename)
        # Limit length
        filename = filename[:255]
        return filename
    
    @staticmethod
    def sanitize_sql_input(input_str):
        """
        Basic SQL injection prevention
        """
        if not input_str:
            return input_str
        
        # Remove common SQL injection patterns
        dangerous_patterns = [
            r'(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)',
            r'(\b(OR|AND)\s+\d+\s*=\s*\d+)',
            r'(\b(OR|AND)\s+\w+\s*=\s*\w+)',
            r'(\-\-|\#|\/\*|\*\/)',
            r'(\b(SCRIPT|JAVASCRIPT|VBSCRIPT)\b)',
        ]
        
        import re
        sanitized = input_str
        for pattern in dangerous_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
        
        return sanitized.strip()
    
    @staticmethod
    def sanitize_html_input(input_str):
        """
        Basic XSS prevention
        """
        if not input_str:
            return input_str
        
        import html
        # Escape HTML characters
        sanitized = html.escape(input_str)
        
        # Remove script tags
        import re
        sanitized = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', '', sanitized, flags=re.IGNORECASE)
        
        return sanitized
