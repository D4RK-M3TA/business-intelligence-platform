#!/usr/bin/env python3
"""
Test script to verify email configuration
"""
import os
import django
from django.conf import settings
from django.core.mail import send_mail

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

def test_email_configuration():
    """Test email configuration"""
    print("=== Testing Email Configuration ===")
    print(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
    print(f"EMAIL_HOST: {settings.EMAIL_HOST}")
    print(f"EMAIL_PORT: {settings.EMAIL_PORT}")
    print(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
    print(f"EMAIL_USE_SSL: {settings.EMAIL_USE_SSL}")
    print(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
    print(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
    
    # Test email sending
    try:
        print("\n=== Sending Test Email ===")
        send_mail(
            subject='Test Email from Menilinks BI Platform',
            message='This is a test email to verify email configuration is working.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=['tebellokmoloto152@gmail.com'],
            fail_silently=False,
        )
        print("✅ Test email sent successfully!")
        print("Check your email inbox for the test message.")
        
    except Exception as e:
        print(f"❌ Email sending failed: {e}")
        print("\n=== Troubleshooting Tips ===")
        print("1. Make sure you've updated the .env file with your Gmail credentials")
        print("2. Ensure you're using an App Password (not your regular Gmail password)")
        print("3. Check that 2-Factor Authentication is enabled on your Google account")
        print("4. Verify the EMAIL_HOST_USER and EMAIL_HOST_PASSWORD in .env file")

if __name__ == '__main__':
    test_email_configuration()

















































































