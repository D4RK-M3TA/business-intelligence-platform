from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model
import pyotp
import base64
import os
import uuid

User = get_user_model()


class MFASettings(models.Model):
    """MFA Settings model"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='mfa_settings')
    secret_key = models.CharField(max_length=32, blank=True)
    is_enabled = models.BooleanField(default=False)
    backup_codes = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    email_otp = models.CharField(max_length=6, blank=True, null=True)
    email_otp_expiry = models.DateTimeField(blank=True, null=True)

    def generate_secret_key(self):
        """Generate a new secret key for TOTP"""
        self.secret_key = base64.b32encode(os.urandom(10)).decode('utf-8')
        self.save()
        return self.secret_key

    def generate_backup_codes(self, count=10):
        """Generate backup codes for emergency access"""
        backup_codes = [base64.b32encode(os.urandom(5)).decode('utf-8')[:8] for _ in range(count)]
        self.backup_codes = backup_codes
        self.save()
        return backup_codes

    def verify_totp(self, code):
        """Verify a TOTP code"""
        if not self.secret_key:
            return False
        totp = pyotp.TOTP(self.secret_key)
        return totp.verify(code)

    def verify_backup_code(self, code):
        """Verify and consume a backup code"""
        if code in self.backup_codes:
            self.backup_codes.remove(code)
            self.save()
            return True
        return False

    def get_provisioning_uri(self):
        """Get the provisioning URI for QR code generation"""
        if not self.secret_key:
            return None
        totp = pyotp.TOTP(self.secret_key)
        return totp.provisioning_uri(self.user.email, issuer_name="Menilinks BI Platform")

    def __str__(self):
        return f"MFA Settings for {self.user.username}"


class MFADevice(models.Model):
    """MFA Device model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mfa_devices')
    name = models.CharField(max_length=100)
    device_type = models.CharField(
        max_length=20,
        choices=[
            ('authenticator', 'Authenticator App'),
            ('sms', 'SMS'),
            ('email', 'Email'),
            ('hardware', 'Hardware Token'),
        ]
    )
    secret_key = models.CharField(max_length=32, blank=True)
    is_enabled = models.BooleanField(default=True)
    is_primary = models.BooleanField(default=False)
    last_used = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def generate_secret_key(self):
        """Generate a new secret key for TOTP"""
        self.secret_key = base64.b32encode(os.urandom(10)).decode('utf-8')
        self.save()
        return self.secret_key

    def verify_totp(self, code):
        """Verify a TOTP code"""
        if not self.secret_key:
            return False
        totp = pyotp.TOTP(self.secret_key)
        return totp.verify(code)

    def get_provisioning_uri(self):
        """Get the provisioning URI for QR code generation"""
        if not self.secret_key:
            return None
        totp = pyotp.TOTP(self.secret_key)
        return totp.provisioning_uri(self.user.email, issuer_name="Menilinks BI Platform")

    def __str__(self):
        return f"{self.name} ({self.device_type}) for {self.user.username}"

    class Meta:
        ordering = ['-created_at']


class BackupCode(models.Model):
    """Backup Code model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='backup_codes')
    code = models.CharField(max_length=10, unique=True)
    is_used = models.BooleanField(default=False)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Backup code for {self.user.username}"

    class Meta:
        ordering = ['-created_at']
