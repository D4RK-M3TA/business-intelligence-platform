#!/usr/bin/env python
"""
Test script to verify reports endpoint access
"""

import os
import sys
import django

# Setup Django first
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

# Now import Django modules
import requests
from django.test import Client
from django.contrib.auth.models import User

def test_reports_endpoint():
    """Test the reports endpoint with proper authentication"""
    print("🧪 Testing Reports Endpoint Access")
    print("=" * 50)
    
    # Create Django test client
    client = Client()
    
    # Get admin user
    admin_user = User.objects.filter(username='admin').first()
    if not admin_user:
        print("❌ Admin user not found!")
        return False
    
    print(f"✅ Admin user found: {admin_user.username}")
    print(f"   - Is superuser: {admin_user.is_superuser}")
    print(f"   - Is staff: {admin_user.is_staff}")
    print(f"   - Is active: {admin_user.is_active}")
    
    # Login as admin user
    login_success = client.login(username='admin', password='admin')
    if not login_success:
        print("❌ Failed to login as admin user")
        return False
    
    print("✅ Successfully logged in as admin")
    
    # Test reports endpoint
    print("\n📊 Testing /api/v1/reports/reports/ endpoint...")
    response = client.get('/api/v1/reports/reports/')
    
    print(f"   - Status Code: {response.status_code}")
    print(f"   - Content Type: {response.get('Content-Type', 'Unknown')}")
    
    if response.status_code == 200:
        print("✅ Reports endpoint accessible!")
        try:
            data = response.json()
            if data.get('success'):
                reports = data.get('data', {}).get('reports', [])
                print(f"   - Found {len(reports)} reports")
                print(f"   - Summary: {data.get('data', {}).get('summary', {})}")
            else:
                print(f"   - API Error: {data.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"   - Response parsing error: {e}")
        return True
    else:
        print(f"❌ Reports endpoint failed with status {response.status_code}")
        try:
            error_data = response.json()
            print(f"   - Error: {error_data}")
        except:
            print(f"   - Response: {response.content.decode()[:200]}...")
        return False

def test_other_endpoints():
    """Test other API endpoints for comparison"""
    print("\n🔍 Testing Other Endpoints for Comparison")
    print("=" * 50)
    
    client = Client()
    client.login(username='admin', password='admin')
    
    endpoints_to_test = [
        '/api/v1/dashboard/',
        '/api/v1/analytics/',
        '/admin/',
    ]
    
    for endpoint in endpoints_to_test:
        print(f"\n📡 Testing {endpoint}...")
        response = client.get(endpoint)
        print(f"   - Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Accessible")
        else:
            print("   ❌ Not accessible")

def test_authentication_status():
    """Test authentication status"""
    print("\n🔐 Testing Authentication Status")
    print("=" * 50)
    
    client = Client()
    
    # Test without login
    print("📡 Testing without authentication...")
    response = client.get('/api/v1/reports/reports/')
    print(f"   - Status: {response.status_code}")
    
    # Test with login
    print("📡 Testing with authentication...")
    client.login(username='admin', password='admin')
    response = client.get('/api/v1/reports/reports/')
    print(f"   - Status: {response.status_code}")
    
    # Test session
    print("📡 Testing session...")
    session = client.session
    print(f"   - Session key: {session.session_key}")
    print(f"   - User in session: {session.get('_auth_user_id', 'None')}")

def main():
    """Run all tests"""
    print("🛡️  MENILINKS BI PLATFORM - REPORTS ACCESS TEST")
    print("=" * 60)
    
    try:
        # Test authentication status
        test_authentication_status()
        
        # Test reports endpoint
        success = test_reports_endpoint()
        
        # Test other endpoints
        test_other_endpoints()
        
        print("\n" + "=" * 60)
        if success:
            print("🎉 REPORTS ENDPOINT TEST PASSED!")
            print("✅ Admin user can access reports endpoint")
        else:
            print("❌ REPORTS ENDPOINT TEST FAILED!")
            print("❌ Admin user cannot access reports endpoint")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
