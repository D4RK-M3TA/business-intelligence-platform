#!/usr/bin/env python3
"""
Test Setup Script for Menilinks BI Platform
Verifies that all components are working correctly
"""

import os
import sys
import django
import requests
import subprocess
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from django.test import TestCase
from django.contrib.auth.models import User
from django.db import connection


def test_database_connection():
    """Test database connection"""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result[0] == 1:
                print("✅ Database connection: OK")
                return True
    except Exception as e:
        print(f"❌ Database connection: FAILED - {str(e)}")
        return False


def test_django_models():
    """Test Django models"""
    try:
        # Test user creation
        user = User.objects.create_user(
            username='test_user',
            email='test@example.com',
            password='test123'
        )
        user.delete()
        print("✅ Django models: OK")
        return True
    except Exception as e:
        print(f"❌ Django models: FAILED - {str(e)}")
        return False


def test_api_endpoints():
    """Test API endpoints"""
    base_url = "http://localhost:8000"
    endpoints = [
        "/api/docs/",
        "/admin/",
        "/api/v1/auth/",
    ]
    
    results = []
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            if response.status_code in [200, 302, 401]:  # OK, Redirect, Unauthorized
                print(f"✅ API endpoint {endpoint}: OK ({response.status_code})")
                results.append(True)
            else:
                print(f"❌ API endpoint {endpoint}: FAILED ({response.status_code})")
                results.append(False)
        except requests.exceptions.RequestException as e:
            print(f"❌ API endpoint {endpoint}: FAILED - {str(e)}")
            results.append(False)
    
    return all(results)


def test_frontend():
    """Test frontend application"""
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend application: OK")
            return True
        else:
            print(f"❌ Frontend application: FAILED ({response.status_code})")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Frontend application: FAILED - {str(e)}")
        return False


def test_airflow():
    """Test Airflow webserver"""
    try:
        response = requests.get("http://localhost:8080", timeout=5)
        if response.status_code == 200:
            print("✅ Airflow webserver: OK")
            return True
        else:
            print(f"❌ Airflow webserver: FAILED ({response.status_code})")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Airflow webserver: FAILED - {str(e)}")
        return False


def test_redis():
    """Test Redis connection"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis connection: OK")
        return True
    except Exception as e:
        print(f"❌ Redis connection: FAILED - {str(e)}")
        return False


def test_docker_services():
    """Test Docker services"""
    try:
        result = subprocess.run(
            ["docker-compose", "ps"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print("✅ Docker services: OK")
            return True
        else:
            print(f"❌ Docker services: FAILED - {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Docker services: FAILED - {str(e)}")
        return False


def test_file_permissions():
    """Test file permissions"""
    required_files = [
        "../backend/manage.py",
        "../frontend/package.json",
        "../docker-compose.yml",
        "../README.md"
    ]
    
    results = []
    for file_path in required_files:
        full_path = os.path.join(os.path.dirname(__file__), file_path)
        if os.path.exists(full_path):
            print(f"✅ File {file_path}: OK")
            results.append(True)
        else:
            print(f"❌ File {file_path}: MISSING")
            results.append(False)
    
    return all(results)


def test_environment_variables():
    """Test environment variables"""
    required_vars = [
        'DEBUG',
        'SECRET_KEY',
        'DATABASE_URL',
        'REDIS_URL'
    ]
    
    results = []
    for var in required_vars:
        if os.getenv(var):
            print(f"✅ Environment variable {var}: OK")
            results.append(True)
        else:
            print(f"❌ Environment variable {var}: MISSING")
            results.append(False)
    
    return all(results)


def main():
    """Main test function"""
    print("🧪 Testing Menilinks BI Platform Setup...")
    print("=" * 50)
    
    tests = [
        ("File Permissions", test_file_permissions),
        ("Environment Variables", test_environment_variables),
        ("Docker Services", test_docker_services),
        ("Database Connection", test_database_connection),
        ("Django Models", test_django_models),
        ("Redis Connection", test_redis),
        ("Airflow Webserver", test_airflow),
        ("Frontend Application", test_frontend),
        ("API Endpoints", test_api_endpoints),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Testing {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {str(e)}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status}")
        if result:
            passed += 1
    
    print("=" * 50)
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("\n🎉 All tests passed! The BI platform is ready to use.")
        print("\nNext steps:")
        print("1. Load sample data: python scripts/load_sample_data.py")
        print("2. Access the application:")
        print("   - Frontend: http://localhost:3000")
        print("   - Backend API: http://localhost:8000")
        print("   - API Docs: http://localhost:8000/api/docs/")
        print("   - Airflow: http://localhost:8080")
        print("3. Login with default credentials:")
        print("   - Admin: admin/admin123")
        print("   - Operator: operator/operator123")
        print("   - Manager: manager/manager123")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("1. Ensure all Docker containers are running: docker-compose up -d")
        print("2. Check environment variables in .env file")
        print("3. Verify database connection settings")
        print("4. Check service logs: docker-compose logs")
    
    return passed == total


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1) 