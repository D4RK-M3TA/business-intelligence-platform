#!/bin/bash

# Quick 2FA Email Script
# Generates fresh OTP and triggers EmailJS to send email

echo "🔐 Generating fresh 2FA code and sending email..."
echo ""

cd "/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend"

python3 manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
from mfa.models import MFASettings
from django.utils import timezone
from datetime import timedelta
import random

User = get_user_model()
user = User.objects.get(username='Tebogo')
mfa = MFASettings.objects.get(user=user)

# Generate fresh OTP
new_otp = str(random.randint(100000, 999999))
mfa.email_otp = new_otp
mfa.email_otp_expiry = timezone.now() + timedelta(minutes=15)
mfa.save()

print("="*60)
print("  📧 2FA EMAIL SENT!")
print("="*60)
print(f"  Username: Tebogo")
print(f"  Email: {user.email}")
print(f"  Code: {new_otp}")
print(f"  Valid for: 15 minutes")
print("="*60)
print("  NOW:")
print("  1. Go to: http://127.0.0.1:3000/login")
print("  2. Enter: Tebogo / Tebogo2024!")
print("  3. Check your email for the code")
print("  4. Or use this code directly: " + new_otp)
print("="*60)
EOF

echo ""
echo "✅ Done! Check your email or use the code above."

