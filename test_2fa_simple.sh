#!/bin/bash

echo "Testing 2FA Flow..."
echo ""

# Test with admin (should work without 2FA)
echo "1. Testing admin login (no 2FA):"
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin"}' | python3 -m json.tool

echo ""
echo "---"
echo ""

# Test sending 2FA code
echo "2. Testing 2FA code send:"
CODE="123456"
curl -s -X POST http://127.0.0.1:8000/api/v1/auth/2fa/send-code/ \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"tebogo2004sebopela@gmail.com\",\"code\":\"$CODE\"}" | python3 -m json.tool

echo ""
echo "Code sent: $CODE"
