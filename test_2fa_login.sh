#!/bin/bash

# Quick 2FA Login Test Script
# This tests the complete 2FA flow

echo "================================"
echo "2FA Login Flow Test"
echo "================================"
echo ""

# Configuration
BASE_URL="http://127.0.0.1:8000/api/v1"
USERNAME="Tebogo"
PASSWORD="Tebogo@2004"
EMAIL="tebogo2004sebopela@gmail.com"

echo "Step 1: Initial login (should require 2FA)"
echo "-------------------------------------------"
RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" -X POST \
  "${BASE_URL}/auth/auth/login/" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"${USERNAME}\",\"password\":\"${PASSWORD}\"}")

HTTP_CODE=$(echo "$RESPONSE" | grep "HTTP_CODE:" | cut -d: -f2)
BODY=$(echo "$RESPONSE" | sed '/HTTP_CODE:/d')

echo "HTTP Status: $HTTP_CODE"
echo "Response: $BODY"
echo ""

if [ "$HTTP_CODE" == "401" ]; then
    echo "✓ 2FA required (expected)"
    echo ""
    
    echo "Step 2: Send 2FA code"
    echo "-------------------------------------------"
    # Generate a random 6-digit code
    CODE=$(printf "%06d" $((RANDOM % 1000000)))
    echo "Generated code: $CODE"
    
    SEND_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" -X POST \
      "${BASE_URL}/auth/2fa/send-code/" \
      -H "Content-Type: application/json" \
      -d "{\"email\":\"${EMAIL}\",\"code\":\"${CODE}\"}")
    
    SEND_HTTP_CODE=$(echo "$SEND_RESPONSE" | grep "HTTP_CODE:" | cut -d: -f2)
    SEND_BODY=$(echo "$SEND_RESPONSE" | sed '/HTTP_CODE:/d')
    
    echo "HTTP Status: $SEND_HTTP_CODE"
    echo "Response: $SEND_BODY"
    echo ""
    
    if [ "$SEND_HTTP_CODE" == "200" ]; then
        echo "✓ 2FA code sent successfully"
        echo ""
        
        echo "Step 3: Verify 2FA code"
        echo "-------------------------------------------"
        VERIFY_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" -X POST \
          "${BASE_URL}/auth/2fa/verify-code/" \
          -H "Content-Type: application/json" \
          -d "{\"username\":\"${USERNAME}\",\"password\":\"${PASSWORD}\",\"two_factor_code\":\"${CODE}\"}")
        
        VERIFY_HTTP_CODE=$(echo "$VERIFY_RESPONSE" | grep "HTTP_CODE:" | cut -d: -f2)
        VERIFY_BODY=$(echo "$VERIFY_RESPONSE" | sed '/HTTP_CODE:/d')
        
        echo "HTTP Status: $VERIFY_HTTP_CODE"
        echo "Response: $VERIFY_BODY"
        echo ""
        
        if [ "$VERIFY_HTTP_CODE" == "200" ]; then
            echo "✓✓✓ SUCCESS! 2FA login completed"
            TOKEN=$(echo "$VERIFY_BODY" | grep -o '"token":"[^"]*' | cut -d'"' -f4)
            echo "Token: $TOKEN"
        else
            echo "✗ 2FA verification failed"
        fi
    else
        echo "✗ Failed to send 2FA code"
    fi
elif [ "$HTTP_CODE" == "200" ]; then
    echo "✓ Login successful without 2FA (admin user)"
else
    echo "✗ Unexpected response"
fi

echo ""
echo "================================"
echo "Test Complete"
echo "================================"

