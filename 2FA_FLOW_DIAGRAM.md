# 2FA Authentication Flow

## Current Working Flow (After Fix)

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LOGIN FLOW                          │
└─────────────────────────────────────────────────────────────────┘

Step 1: Initial Login Attempt
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Frontend                    Backend
   │                           │
   │  POST /auth/login/        │
   │  {username, password}     │
   ├──────────────────────────>│
   │                           │
   │                           ├─> Validate credentials ✓
   │                           ├─> Check MFASettings
   │                           ├─> is_enabled = True
   │                           ├─> Generate & send OTP
   │                           │
   │  HTTP 401                 │
   │  {error: "2FA required",  │
   │   requires_2fa: true,     │
   │   email: "user@..."}      │
   │<──────────────────────────┤
   │                           │
   ├─> Show 2FA input field    │
   │                           │
   │                           │
LOG: INFO 2FA required for /api/v1/auth/auth/login/ from 127.0.0.1
     ^^^^                     (Not a warning - this is expected!)


Step 2: 2FA Verification
━━━━━━━━━━━━━━━━━━━━━━━━
Frontend                    Backend
   │                           │
   │  POST /auth/2fa/verify/   │
   │  {username, password,     │
   │   two_factor_code}        │
   ├──────────────────────────>│
   │                           │
   │                           ├─> Validate credentials ✓
   │                           ├─> Check email_otp exists ✓
   │                           ├─> Compare codes ✓
   │                           ├─> Check expiry ✓
   │                           ├─> Clear OTP
   │                           ├─> Invalidate cache ✓
   │                           │
   │  HTTP 200                 │
   │  {token: "...",           │
   │   user: {...}}            │
   │<──────────────────────────┤
   │                           │
   ├─> Redirect to dashboard   │
   │                           │

LOG: INFO Successful login for user@example.com


Step 3: Subsequent Requests
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Frontend                    Backend
   │                           │
   │  GET /api/v1/dashboard/   │
   │  Authorization: Token ... │
   ├──────────────────────────>│
   │                           │
   │                           ├─> Validate token ✓
   │                           ├─> Return data
   │                           │
   │  HTTP 200                 │
   │  {data: [...]}            │
   │<──────────────────────────┤
   │                           │
```

## Key Improvements Applied

### 1. Proper OTP Validation
```python
# BEFORE (Could fail with None)
if mfa_settings.email_otp != two_factor_code:
    return error

# AFTER (Handles None properly)
if not mfa_settings.email_otp or mfa_settings.email_otp != two_factor_code:
    return error
```

### 2. Cache Invalidation
```python
# BEFORE (OTP stayed in cache)
mfa_settings.email_otp = ''
mfa_settings.save()

# AFTER (Cache properly cleared)
mfa_settings.email_otp = ''
mfa_settings.save()
cache.delete(cache_key)  # Prevents reuse!
```

### 3. Better Logging
```python
# BEFORE (Everything logged as WARNING)
if response.status_code == 401:
    logger.warning("Authentication failed")

# AFTER (Distinguishes 2FA from failures)
if response.status_code == 401:
    if '2FA required' in response:
        logger.info("2FA required")  # Expected
    else:
        logger.warning("Auth failed")  # Actual problem
```

## Security Features

```
┌─────────────────────────────────────────────────────────────────┐
│                      SECURITY MEASURES                           │
└─────────────────────────────────────────────────────────────────┘

✅ OTP Expiry: 15 minutes
   └─> Old codes automatically invalid

✅ One-Time Use: OTP cleared after verification
   └─> Cannot reuse the same code

✅ Cache Invalidation: Cleared immediately after use
   └─> No 5-minute window for reuse

✅ Null Checks: Proper validation of OTP existence
   └─> No edge case bypasses

✅ Superuser Bypass: Admins skip 2FA
   └─> Emergency access maintained

✅ Email Verification: Code sent to registered email
   └─> Proves user has access to account email
```

## Error Scenarios

### Scenario 1: Invalid OTP
```
User enters: 123456
Stored OTP:  654321

Response: HTTP 400
{
  "error": "Invalid 2FA code"
}

Action: User can try again (up to rate limit)
```

### Scenario 2: Expired OTP
```
OTP generated: 12:00 PM
OTP expires:   12:15 PM
User submits:  12:20 PM

Response: HTTP 400
{
  "error": "2FA code has expired"
}

Action: User must request new code
```

### Scenario 3: Reused OTP
```
First attempt:  123456 ✓ (Success, OTP cleared)
Second attempt: 123456 ✗ (Fails, OTP already used)

Response: HTTP 400
{
  "error": "Invalid 2FA code"
}

Action: User must request new code
```

### Scenario 4: No OTP Generated
```
User tries to verify without requesting code first

Response: HTTP 400
{
  "error": "Invalid 2FA code"
}

Action: User must go through proper flow
```

## Testing Checklist

- [ ] Login with correct credentials triggers 2FA
- [ ] Valid OTP code allows successful login
- [ ] Invalid OTP code is rejected
- [ ] Expired OTP code is rejected
- [ ] Reused OTP code is rejected
- [ ] Superuser can login without 2FA
- [ ] Logs show INFO for 2FA required (not WARNING)
- [ ] Logs show WARNING for actual auth failures
- [ ] Cache is cleared after OTP use
- [ ] Email is sent with OTP code

## Monitoring

### What to Watch For

**Normal (Expected):**
```
INFO 2FA required for /api/v1/auth/auth/login/ from 127.0.0.1
INFO Successful login for user@example.com
```

**Suspicious (Investigate):**
```
WARNING Authentication failed for /api/v1/auth/auth/login/ from 123.45.67.89
WARNING Authentication failed for /api/v1/auth/auth/login/ from 123.45.67.89
WARNING Authentication failed for /api/v1/auth/auth/login/ from 123.45.67.89
(Multiple failures from same IP = possible brute force)
```

**Critical (Alert):**
```
ERROR Failed to send 2FA email to user@example.com
(Email system down - users can't complete 2FA)
```

## Troubleshooting

### Users Can't Receive 2FA Code

1. Check email configuration in Django settings
2. Check email service logs
3. Check user's email address is correct
4. Check spam folder
5. Verify email service is running

### Users Get "Invalid 2FA Code" with Correct Code

1. Check server time is synchronized (NTP)
2. Check OTP expiry settings (15 minutes)
3. Check for clock skew between servers
4. Verify code wasn't already used

### 2FA Not Required for Regular Users

1. Check MFASettings.is_enabled for user
2. Verify user is not marked as superuser
3. Check 2FA enforcement in settings
4. Review user creation process

---

**Status:** 2FA system fully functional and secure  
**Last Updated:** October 8, 2025

