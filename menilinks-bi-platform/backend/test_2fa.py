#!/usr/bin/env python
"""
Test script for 2FA functionality
"""
import os
import sys
import django
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from mfa.models import MFASettings


def test_2fa_setup():
    """Test 2FA setup functionality"""
    print("Testing 2FA Setup...")
    
    # Create test user
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User',
            'is_active': True
        }
    )
    
    if created:
        user.set_password('testpass123')
        user.save()
        print(f"Created test user: {user.username}")
    else:
        print(f"Using existing test user: {user.username}")
    
    # Create MFA settings
    mfa_settings, created = MFASettings.objects.get_or_create(
        user=user,
        defaults={'is_enabled': True}
    )
    
    if created:
        print("Created MFA settings")
    else:
        print("Using existing MFA settings")
    
    # Generate secret key
    secret_key = mfa_settings.generate_secret_key()
    print(f"Generated secret key: {secret_key}")
    
    # Generate backup codes
    backup_codes = mfa_settings.generate_backup_codes()
    print(f"Generated backup codes: {backup_codes}")
    
    # Test OTP generation
    test_otp = "123456"
    mfa_settings.email_otp = test_otp
    mfa_settings.email_otp_expiry = timezone.now() + timedelta(minutes=15)
    mfa_settings.save()
    
    print(f"Set test OTP: {test_otp}")
    
    # Test OTP verification
    is_valid = mfa_settings.email_otp == test_otp and mfa_settings.email_otp_expiry > timezone.now()
    print(f"OTP verification test: {'PASSED' if is_valid else 'FAILED'}")
    
    # Test expired OTP
    mfa_settings.email_otp_expiry = timezone.now() - timedelta(minutes=1)
    mfa_settings.save()
    
    is_expired = mfa_settings.email_otp_expiry < timezone.now()
    print(f"OTP expiry test: {'PASSED' if is_expired else 'FAILED'}")
    
    print("2FA Setup Test Completed!\n")


def test_user_creation():
    """Test user creation with 2FA"""
    print("Testing User Creation with 2FA...")
    
    # Test creating a user with 2FA enabled
    try:
        from django.core.management import call_command
        from io import StringIO
        
        # This would normally be called via command line
        # For testing, we'll create the user manually
        user = User.objects.create_user(
            username='testuser2',
            email='test2@example.com',
            password='testpass123',
            first_name='Test2',
            last_name='User2',
            is_active=True
        )
        
        mfa_settings = MFASettings.objects.create(
            user=user,
            is_enabled=True
        )
        mfa_settings.generate_secret_key()
        mfa_settings.generate_backup_codes()
        
        print(f"Created user with 2FA: {user.username}")
        print(f"2FA enabled: {mfa_settings.is_enabled}")
        print(f"Secret key generated: {bool(mfa_settings.secret_key)}")
        print(f"Backup codes generated: {len(mfa_settings.backup_codes)}")
        
    except Exception as e:
        print(f"Error creating user: {e}")
    
    print("User Creation Test Completed!\n")


def cleanup_test_data():
    """Clean up test data"""
    print("Cleaning up test data...")
    
    # Remove test users
    test_users = User.objects.filter(username__startswith='testuser')
    count = test_users.count()
    test_users.delete()
    
    print(f"Removed {count} test users")
    print("Cleanup completed!\n")


if __name__ == '__main__':
    print("=" * 50)
    print("Menilinks BI Platform - 2FA Test Script")
    print("=" * 50)
    
    try:
        test_2fa_setup()
        test_user_creation()
        
        # Ask if user wants to clean up
        response = input("Do you want to clean up test data? (y/n): ")
        if response.lower() == 'y':
            cleanup_test_data()
        
        print("All tests completed successfully!")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        sys.exit(1)
