#!/usr/bin/env python3
"""
Quick 2FA Management Script
Helps you manage 2FA settings for users
"""

import os
import sys
import django

# Setup Django
backend_path = "/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend"
sys.path.append(backend_path)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from django.contrib.auth import get_user_model
from mfa.models import MFASettings
from django.utils import timezone

User = get_user_model()

def show_menu():
    print("\n" + "="*60)
    print("  2FA MANAGEMENT TOOL")
    print("="*60)
    print("\n1. Show all users and their 2FA status")
    print("2. Disable 2FA for a user")
    print("3. Enable 2FA for a user")
    print("4. Show current OTP for a user")
    print("5. Clear OTP for a user")
    print("6. Disable 2FA for ALL users")
    print("7. Exit")
    print("\nChoice: ", end='')

def list_users():
    print("\n" + "="*60)
    print("  USER LIST")
    print("="*60)
    
    users = User.objects.all().order_by('username')
    for user in users:
        try:
            mfa = MFASettings.objects.get(user=user)
            status = "✓ ENABLED" if mfa.is_enabled else "✗ DISABLED"
            has_otp = "📧 Has OTP" if mfa.email_otp else ""
        except MFASettings.DoesNotExist:
            status = "✗ DISABLED"
            has_otp = ""
        
        superuser = "👑 ADMIN" if user.is_superuser else ""
        print(f"\n{user.username}")
        print(f"  Email: {user.email}")
        print(f"  2FA: {status} {has_otp} {superuser}")

def disable_2fa(username):
    try:
        user = User.objects.get(username=username)
        mfa, created = MFASettings.objects.get_or_create(user=user)
        mfa.is_enabled = False
        mfa.email_otp = ''
        mfa.save()
        print(f"\n✓ 2FA disabled for {username}")
    except User.DoesNotExist:
        print(f"\n✗ User '{username}' not found")

def enable_2fa(username):
    try:
        user = User.objects.get(username=username)
        mfa, created = MFASettings.objects.get_or_create(user=user)
        mfa.is_enabled = True
        mfa.save()
        print(f"\n✓ 2FA enabled for {username}")
    except User.DoesNotExist:
        print(f"\n✗ User '{username}' not found")

def show_otp(username):
    try:
        user = User.objects.get(username=username)
        mfa = MFASettings.objects.get(user=user)
        
        if mfa.email_otp:
            if mfa.email_otp_expiry and mfa.email_otp_expiry > timezone.now():
                print(f"\n✓ Current OTP for {username}: {mfa.email_otp}")
                print(f"  Expires: {mfa.email_otp_expiry}")
            else:
                print(f"\n✗ OTP expired")
                print(f"  Old OTP: {mfa.email_otp}")
                print(f"  Expired: {mfa.email_otp_expiry}")
        else:
            print(f"\n✗ No OTP found for {username}")
            print("  Try logging in to generate a new OTP")
    except User.DoesNotExist:
        print(f"\n✗ User '{username}' not found")
    except MFASettings.DoesNotExist:
        print(f"\n✗ No MFA settings for {username}")

def clear_otp(username):
    try:
        user = User.objects.get(username=username)
        mfa = MFASettings.objects.get(user=user)
        mfa.email_otp = ''
        mfa.save()
        print(f"\n✓ OTP cleared for {username}")
    except User.DoesNotExist:
        print(f"\n✗ User '{username}' not found")
    except MFASettings.DoesNotExist:
        print(f"\n✗ No MFA settings for {username}")

def disable_all_2fa():
    print("\n⚠️  This will disable 2FA for ALL users!")
    confirm = input("Are you sure? (yes/no): ")
    
    if confirm.lower() == 'yes':
        count = 0
        for user in User.objects.all():
            try:
                mfa = MFASettings.objects.get(user=user)
                if mfa.is_enabled:
                    mfa.is_enabled = False
                    mfa.email_otp = ''
                    mfa.save()
                    count += 1
                    print(f"  ✓ Disabled for {user.username}")
            except MFASettings.DoesNotExist:
                pass
        print(f"\n✓ 2FA disabled for {count} users")
    else:
        print("\n✗ Cancelled")

def main():
    while True:
        show_menu()
        choice = input().strip()
        
        if choice == '1':
            list_users()
        elif choice == '2':
            username = input("\nEnter username: ").strip()
            disable_2fa(username)
        elif choice == '3':
            username = input("\nEnter username: ").strip()
            enable_2fa(username)
        elif choice == '4':
            username = input("\nEnter username: ").strip()
            show_otp(username)
        elif choice == '5':
            username = input("\nEnter username: ").strip()
            clear_otp(username)
        elif choice == '6':
            disable_all_2fa()
        elif choice == '7':
            print("\nGoodbye!")
            break
        else:
            print("\n✗ Invalid choice")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        sys.exit(0)

