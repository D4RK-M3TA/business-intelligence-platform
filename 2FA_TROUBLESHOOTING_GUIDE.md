# 2FA Login Troubleshooting Guide

## Your Current Issue

You're seeing:
```
INFO 2FA required for /api/v1/auth/auth/login/ from 127.0.0.1
WARNING Unauthorized: /api/v1/auth/auth/login/
WARNING "POST /api/v1/auth/auth/login/ HTTP/1.1" 401 105
```

This is **NORMAL** - it means 2FA is required. But you're not able to complete the login.

## Step-by-Step Debugging

### Step 1: Check Which User You're Using

Run this command to see all users and their 2FA status:
```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
python3 manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
from mfa.models import MFASettings

User = get_user_model()
for user in User.objects.all():
    print(f"{user.username}: superuser={user.is_superuser}, email={user.email}")
    try:
        mfa = MFASettings.objects.get(user=user)
        print(f"  2FA enabled: {mfa.is_enabled}")
    except:
        print(f"  2FA enabled: False (no settings)")
EOF
```

### Step 2: Option A - Login as Admin (No 2FA)

The **admin** user doesn't have 2FA enabled. You can login as admin to bypass 2FA:

**Username:** `admin`  
**Password:** Check your Django superuser password

If you don't know the admin password, reset it:
```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
python3 manage.py changepassword admin
```

### Step 3: Option B - Disable 2FA for a User

If you want to disable 2FA for a specific user (e.g., "Tebogo"):

```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
python3 manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
from mfa.models import MFASettings

User = get_user_model()
user = User.objects.get(username='Tebogo')  # Change username here
mfa = MFASettings.objects.get(user=user)
mfa.is_enabled = False
mfa.email_otp = ''
mfa.save()
print(f"2FA disabled for {user.username}")
EOF
```

### Step 4: Option C - Complete the 2FA Flow

If you want to use 2FA properly:

1. **Open Browser Console** (F12 → Console tab)

2. **Try to login** with your username/password

3. **Check the console** for messages like:
   ```
   Generated 2FA code: 123456
   Sending to email: your@email.com
   ```

4. **Look for the code** in:
   - Browser console logs
   - Toast notification (top of screen)
   - Your email inbox
   - Spam folder

5. **Enter the 6-digit code** in the 2FA input field

6. **Submit** to complete login

### Step 5: Manual 2FA Test

Test the 2FA flow manually:

```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform

# 1. Try to login (will require 2FA)
curl -X POST http://127.0.0.1:8000/api/v1/auth/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"Tebogo","password":"YOUR_PASSWORD"}'

# You should see: {"error":"Two-factor authentication required",...}

# 2. Send a 2FA code
curl -X POST http://127.0.0.1:8000/api/v1/auth/2fa/send-code/ \
  -H "Content-Type: application/json" \
  -d '{"email":"tebogo2004sebopela@gmail.com","code":"123456"}'

# You should see: {"status":"2FA code sent successfully",...}

# 3. Verify with the code
curl -X POST http://127.0.0.1:8000/api/v1/auth/2fa/verify-code/ \
  -H "Content-Type: application/json" \
  -d '{"username":"Tebogo","password":"YOUR_PASSWORD","two_factor_code":"123456"}'

# You should see: {"token":"...","user":{...}}
```

## Common Issues and Solutions

### Issue 1: "Invalid credentials" (400)
**Cause:** Wrong username or password  
**Solution:** Double-check your credentials or reset password

### Issue 2: "2FA required" but no code input appears (401)
**Cause:** Frontend not switching to 2FA step  
**Solution:** 
- Check browser console for JavaScript errors
- Clear browser cache and reload
- Try a different browser

### Issue 3: "Invalid 2FA code" (400)
**Cause:** Code expired, already used, or wrong code  
**Solution:**
- Request a new code (click "Resend Code")
- Check if code is in browser console
- Verify you're entering the correct 6-digit code

### Issue 4: Not receiving email
**Cause:** Email service not configured  
**Solution:**
- Check Django email settings
- Look for code in browser console (it's logged there)
- Look for code in toast notifications
- The code is also stored in database - see Step 5

### Issue 5: Code appears in console but not in email
**Cause:** Email service not configured (this is normal in development)  
**Solution:**
- **This is expected!** The code is shown in:
  1. Browser console
  2. Toast notification at top of screen
  3. Just copy it from there and use it

## Quick Fix: Get Current OTP from Database

If a user has an OTP stored, you can retrieve it:

```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
python3 manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
from mfa.models import MFASettings
from django.utils import timezone

User = get_user_model()
user = User.objects.get(username='Tebogo')  # Change username
mfa = MFASettings.objects.get(user=user)

if mfa.email_otp and mfa.email_otp_expiry > timezone.now():
    print(f"Current valid OTP: {mfa.email_otp}")
    print(f"Expires: {mfa.email_otp_expiry}")
else:
    print("No valid OTP found. Generate a new one by trying to login.")
EOF
```

## Recommended Solution for Development

For development/testing, I recommend **disabling 2FA** for your test users:

```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
python3 manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
from mfa.models import MFASettings

User = get_user_model()

# Disable 2FA for all non-superuser accounts
for user in User.objects.filter(is_superuser=False):
    try:
        mfa = MFASettings.objects.get(user=user)
        mfa.is_enabled = False
        mfa.email_otp = ''
        mfa.save()
        print(f"✓ Disabled 2FA for {user.username}")
    except MFASettings.DoesNotExist:
        print(f"- {user.username} has no MFA settings")
EOF
```

## Check Server Logs

Watch the logs in real-time while you try to login:

```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
tail -f logs/django.log
```

Look for:
- `INFO 2FA required` - This is normal
- `POST /api/v1/auth/2fa/send-code/` - Code being sent
- `POST /api/v1/auth/2fa/verify-code/` - Code being verified
- Any ERROR messages

## Still Having Issues?

1. **Clear everything and start fresh:**
   ```bash
   # Clear browser
   - Clear cache
   - Clear localStorage
   - Hard refresh (Ctrl+Shift+R)
   
   # Restart server
   cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
   # Kill the server (Ctrl+C)
   python manage.py runserver
   ```

2. **Use admin account** (no 2FA) to access the system

3. **Check browser console** for JavaScript errors

4. **Provide me with:**
   - Username you're trying to use
   - Browser console output
   - Whether you see the 2FA input field
   - Any error messages

---

**Quick Answer:** The 401 is normal! You need to either:
1. Use admin account (no 2FA), OR
2. Complete the 2FA flow by entering the code from console/toast, OR
3. Disable 2FA for your user (see Step 3 above)

