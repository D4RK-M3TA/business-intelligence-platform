#!/usr/bin/env python3
"""
Test script to verify 2FA functionality is working correctly
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:8000/api/v1"
LOGIN_URL = f"{BASE_URL}/auth/auth/login/"
SEND_2FA_URL = f"{BASE_URL}/auth/2fa/send-code/"
VERIFY_2FA_URL = f"{BASE_URL}/auth/2fa/verify-code/"

# Test credentials (update with actual test user)
TEST_USERNAME = "testuser"
TEST_PASSWORD = "testpass123"
TEST_EMAIL = "testuser@menilinks.com"

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_login_requires_2fa():
    """Test 1: Login should require 2FA for non-superuser"""
    print_section("TEST 1: Login Requires 2FA")
    
    try:
        response = requests.post(LOGIN_URL, json={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD
        })
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 401:
            data = response.json()
            if data.get('error') == 'Two-factor authentication required' and data.get('requires_2fa'):
                print("✅ TEST PASSED: 2FA is correctly required")
                return True, data.get('email')
            else:
                print("❌ TEST FAILED: Unexpected 401 response")
                return False, None
        elif response.status_code == 200:
            print("⚠️  WARNING: Login succeeded without 2FA (might be superuser)")
            return False, None
        else:
            print(f"❌ TEST FAILED: Unexpected status code {response.status_code}")
            return False, None
            
    except Exception as e:
        print(f"❌ TEST ERROR: {e}")
        return False, None

def test_send_2fa_code(email):
    """Test 2: Send 2FA code"""
    print_section("TEST 2: Send 2FA Code")
    
    try:
        # Generate a test code
        test_code = "123456"
        
        response = requests.post(SEND_2FA_URL, json={
            "email": email,
            "code": test_code
        })
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            if 'status' in data and '2FA code' in data['status']:
                print("✅ TEST PASSED: 2FA code sent successfully")
                return True, test_code
            else:
                print("❌ TEST FAILED: Unexpected success response")
                return False, None
        else:
            print(f"❌ TEST FAILED: Failed to send 2FA code")
            return False, None
            
    except Exception as e:
        print(f"❌ TEST ERROR: {e}")
        return False, None

def test_verify_2fa_code(code):
    """Test 3: Verify 2FA code"""
    print_section("TEST 3: Verify 2FA Code")
    
    try:
        response = requests.post(VERIFY_2FA_URL, json={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD,
            "two_factor_code": code
        })
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            if 'token' in data and 'user' in data:
                print("✅ TEST PASSED: 2FA verification successful")
                return True, data.get('token')
            else:
                print("❌ TEST FAILED: Missing token or user in response")
                return False, None
        else:
            print(f"❌ TEST FAILED: 2FA verification failed")
            return False, None
            
    except Exception as e:
        print(f"❌ TEST ERROR: {e}")
        return False, None

def test_invalid_2fa_code():
    """Test 4: Invalid 2FA code should fail"""
    print_section("TEST 4: Invalid 2FA Code Should Fail")
    
    try:
        response = requests.post(VERIFY_2FA_URL, json={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD,
            "two_factor_code": "999999"  # Invalid code
        })
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 400:
            data = response.json()
            if 'error' in data and 'Invalid' in data['error']:
                print("✅ TEST PASSED: Invalid 2FA code correctly rejected")
                return True
            else:
                print("❌ TEST FAILED: Unexpected error message")
                return False
        else:
            print(f"❌ TEST FAILED: Expected 400 status code, got {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ TEST ERROR: {e}")
        return False

def test_reuse_2fa_code(code):
    """Test 5: Reusing 2FA code should fail"""
    print_section("TEST 5: Reusing 2FA Code Should Fail")
    
    try:
        # Try to use the same code again
        response = requests.post(VERIFY_2FA_URL, json={
            "username": TEST_USERNAME,
            "password": TEST_PASSWORD,
            "two_factor_code": code
        })
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 400:
            data = response.json()
            if 'error' in data and ('Invalid' in data['error'] or 'expired' in data['error'].lower()):
                print("✅ TEST PASSED: Reused 2FA code correctly rejected")
                return True
            else:
                print("❌ TEST FAILED: Unexpected error message")
                return False
        else:
            print(f"❌ TEST FAILED: Expected 400 status code, got {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ TEST ERROR: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("  2FA FUNCTIONALITY TEST SUITE")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)
    
    results = []
    
    # Test 1: Login requires 2FA
    passed, email = test_login_requires_2fa()
    results.append(("Login Requires 2FA", passed))
    
    if not passed or not email:
        print("\n⚠️  Skipping remaining tests - initial login test failed")
        print_summary(results)
        return
    
    # Test 2: Send 2FA code
    passed, code = test_send_2fa_code(email)
    results.append(("Send 2FA Code", passed))
    
    if not passed or not code:
        print("\n⚠️  Skipping remaining tests - send code test failed")
        print_summary(results)
        return
    
    # Test 3: Verify 2FA code
    passed, token = test_verify_2fa_code(code)
    results.append(("Verify 2FA Code", passed))
    
    # Test 4: Invalid 2FA code
    passed = test_invalid_2fa_code()
    results.append(("Invalid 2FA Code Rejection", passed))
    
    # Test 5: Reuse 2FA code (should fail since it was already used)
    if code:
        passed = test_reuse_2fa_code(code)
        results.append(("Reuse 2FA Code Prevention", passed))
    
    # Print summary
    print_summary(results)

def print_summary(results):
    """Print test summary"""
    print_section("TEST SUMMARY")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("\n🎉 All tests passed! 2FA is working correctly.")
    else:
        print(f"\n⚠️  {total_count - passed_count} test(s) failed. Please review the issues above.")

if __name__ == "__main__":
    print("\n⚠️  IMPORTANT: Before running this test:")
    print("1. Make sure the Django server is running (python manage.py runserver)")
    print("2. Update TEST_USERNAME, TEST_PASSWORD, and TEST_EMAIL with valid test credentials")
    print("3. Ensure the test user has 2FA enabled or will have it enabled automatically")
    print("\nPress Enter to continue or Ctrl+C to cancel...")
    
    try:
        input()
        main()
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user.")

