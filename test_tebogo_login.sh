#!/bin/bash

echo "================================"
echo "  TESTING TEBOGO'S 2FA LOGIN"
echo "================================"
echo ""

USERNAME="Tebogo"
EMAIL="tebogo2004sebopela@gmail.com"
OTP="987355"

echo "Step 1: Initial login attempt"
echo "------------------------------"
echo "This should return 401 with '2FA required'"
echo ""

RESPONSE=$(curl -s -X POST http://127.0.0.1:8000/api/v1/auth/auth/login/ \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"${USERNAME}\",\"password\":\"YOUR_PASSWORD_HERE\"}")

echo "$RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE"
echo ""

# Check if 2FA is required
if echo "$RESPONSE" | grep -q "Two-factor authentication required"; then
    echo "✓ 2FA is correctly required"
    echo ""
    echo "Step 2: Verify with OTP"
    echo "------------------------------"
    echo "Using OTP: $OTP"
    echo ""
    
    echo "Now you need to:"
    echo "1. Go to the login page in your browser"
    echo "2. Enter username: $USERNAME"
    echo "3. Enter your password"
    echo "4. When prompted for 2FA code, enter: $OTP"
    echo "5. Click 'Verify & Sign In'"
    echo ""
    echo "OR test via API:"
    echo ""
    echo "curl -X POST http://127.0.0.1:8000/api/v1/auth/2fa/verify-code/ \\"
    echo "  -H 'Content-Type: application/json' \\"
    echo "  -d '{\"username\":\"$USERNAME\",\"password\":\"YOUR_PASSWORD\",\"two_factor_code\":\"$OTP\"}'"
else
    echo "Response: $RESPONSE"
fi

echo ""
echo "================================"
