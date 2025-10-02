#!/usr/bin/env python3
"""
Script to enable 2FA for a user
"""
import os
import django
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from django.contrib.auth.models import User
from mfa.models import MFASettings

def enable_2fa_for_user(username_or_email):
    """Enable 2FA for a user by username or email"""
    try:
        # Try to find user by username first
        if '@' in username_or_email:
            user = User.objects.get(email=username_or_email)
        else:
            user = User.objects.get(username=username_or_email)
        
        # Create or update MFA settings
        mfa_settings, created = MFASettings.objects.get_or_create(user=user)
        mfa_settings.is_enabled = True
        mfa_settings.save()
        
        print(f"✅ 2FA enabled for user: {user.username} ({user.email})")
        return True
        
    except User.DoesNotExist:
        print(f"❌ User not found: {username_or_email}")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def list_all_users():
    """List all users and their 2FA status"""
    print("=== All Users and 2FA Status ===")
    for user in User.objects.all():
        mfa_enabled = MFASettings.objects.filter(user=user, is_enabled=True).exists()
        print(f"User: {user.username}")
        print(f"  Email: {user.email}")
        print(f"  Active: {user.is_active}")
        print(f"  2FA Enabled: {mfa_enabled}")
        print()

if __name__ == '__main__':
    if len(sys.argv) > 1:
        username_or_email = sys.argv[1]
        enable_2fa_for_user(username_or_email)
    else:
        list_all_users()
        print("\nUsage: python3 enable_2fa_for_user.py <username_or_email>")
        print("Example: python3 enable_2fa_for_user.py blackdelta")
        print("Example: python3 enable_2fa_for_user.py tebellomoloto1605@gmail.com")


















