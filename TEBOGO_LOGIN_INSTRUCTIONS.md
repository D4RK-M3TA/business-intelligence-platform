# Login Instructions for Tebogo

## 🎯 Your 2FA Code

**Username:** Tebogo  
**Email:** tebogo2004sebopela@gmail.com  
**2FA Code:** **987355**  
**Valid Until:** 11:01 AM (15 minutes from generation)

---

## 📝 How to Login

### Option 1: Via Web Browser (Recommended)

1. **Open your browser** and go to the login page:
   ```
   http://127.0.0.1:3000/login
   ```

2. **Enter your credentials:**
   - Username: `Tebogo`
   - Password: `[Your Password]`

3. **Click "Sign In"**
   - You'll see: "Two-factor authentication required"
   - The page will show a 2FA code input field

4. **Enter the 2FA code:**
   ```
   987355
   ```

5. **Click "Verify & Sign In"**
   - You should be logged in successfully!

---

### Option 2: Via API (For Testing)

If you want to test via command line:

```bash
# Step 1: Try to login (will require 2FA)
curl -X POST http://127.0.0.1:8000/api/v1/auth/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"Tebogo","password":"YOUR_PASSWORD"}'

# Expected response: {"error":"Two-factor authentication required",...}

# Step 2: Verify with 2FA code
curl -X POST http://127.0.0.1:8000/api/v1/auth/2fa/verify-code/ \
  -H "Content-Type: application/json" \
  -d '{"username":"Tebogo","password":"YOUR_PASSWORD","two_factor_code":"987355"}'

# Expected response: {"token":"...","user":{...}}
```

---

## 🔄 If Code Expires

If the code expires (after 15 minutes), generate a new one:

```bash
cd "/home/d4rk_m3ta/Desktop/COSC300 BI Platform"
python3 manage_2fa.py
# Select option 4 to show current OTP
# Or just try to login again - a new code will be generated
```

---

## 🐛 Troubleshooting

### "Invalid credentials" Error

**Problem:** Wrong password  
**Solution:** Make sure you're using the correct password for Tebogo account

### "Invalid 2FA code" Error

**Problem:** Code expired or wrong code  
**Solution:** Use the code above: `987355`

### Not Seeing 2FA Input Field

**Problem:** Frontend not switching to 2FA step  
**Solution:**
1. Open browser console (F12)
2. Look for error messages
3. Try clearing browser cache
4. Hard refresh (Ctrl+Shift+R)

### Code Expired

**Problem:** Waited more than 15 minutes  
**Solution:** Generate a new code:

```bash
cd /home/d4rk_m3ta/Desktop/COSC300\ BI\ Platform/menilinks-bi-platform/backend
python3 manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
from mfa.models import MFASettings
from django.utils import timezone
from datetime import timedelta
import random

User = get_user_model()
user = User.objects.get(username='Tebogo')
mfa = MFASettings.objects.get(user=user)

new_otp = str(random.randint(100000, 999999))
mfa.email_otp = new_otp
mfa.email_otp_expiry = timezone.now() + timedelta(minutes=15)
mfa.save()

print(f"New OTP: {new_otp}")
EOF
```

---

## 📧 Email Configuration

**Note:** In development, emails might not be sent. That's why I generated the code directly for you. The code is stored in the database and will work for login.

In production, you would receive this code via email at: tebogo2004sebopela@gmail.com

---

## ⚡ Quick Commands

**Check current OTP:**
```bash
python3 manage_2fa.py
# Select option 4, enter "Tebogo"
```

**Disable 2FA (if you want to skip it):**
```bash
python3 manage_2fa.py
# Select option 2, enter "Tebogo"
```

**Watch server logs:**
```bash
cd menilinks-bi-platform/backend
tail -f logs/django.log
```

---

## ✅ Expected Behavior

When you login with the code `987355`, you should see:

1. **In Browser:**
   - Success toast: "Login successful!"
   - Redirect to dashboard
   - You're logged in as Tebogo

2. **In Server Logs:**
   ```
   INFO 2FA required for /api/v1/auth/auth/login/ from 127.0.0.1
   INFO Successful login for tebogo2004sebopela@gmail.com
   ```

3. **In Response:**
   ```json
   {
     "token": "...",
     "user": {
       "username": "Tebogo",
       "email": "tebogo2004sebopela@gmail.com",
       "is_two_factor_enabled": true
     }
   }
   ```

---

## 🎉 Summary

**Your 2FA code is:** `987355`

**Just:**
1. Go to login page
2. Enter username: `Tebogo` and your password
3. Enter 2FA code: `987355`
4. Click "Verify & Sign In"
5. Done! 🎉

The code is valid for 15 minutes from now.

---

**Need help?** Run `python3 manage_2fa.py` for the interactive management tool.

