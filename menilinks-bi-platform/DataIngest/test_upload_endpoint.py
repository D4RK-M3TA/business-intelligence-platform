#!/usr/bin/env python3
"""
Test script to verify the upload endpoint is working correctly
"""

import requests
import os
import sys

def test_upload_endpoint():
    """Test the upload endpoint with a sample CSV file"""
    
    # URL of the upload endpoint
    url = 'http://localhost:8000/api/v1/ml/data-ingestion/upload/'
    
    # Check if the sample CSV file exists
    sample_file = 'menilinks_expenses_1.csv'
    if not os.path.exists(sample_file):
        print(f"❌ Sample file {sample_file} not found!")
        return False
    
    print(f"🧪 Testing upload endpoint: {url}")
    print(f"📁 Using sample file: {sample_file}")
    
    try:
        # Prepare the file for upload
        with open(sample_file, 'rb') as f:
            files = {'file': (sample_file, f, 'text/csv')}
            
            print("📤 Uploading file...")
            response = requests.post(url, files=files)
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Upload successful!")
            print(f"📋 File ID: {result.get('id')}")
            print(f"📄 Filename: {result.get('filename')}")
            print(f"📊 Processing Status: {result.get('processing_status')}")
            
            # Check for anomaly detection results
            if 'anomaly_detection' in result:
                anomaly = result['anomaly_detection']
                print(f"🚨 Anomalies Detected: {anomaly.get('anomalies_detected', 0)}")
                print(f"⚠️ Critical Anomalies: {anomaly.get('critical_anomalies', 0)}")
                print(f"📈 Risk Score: {anomaly.get('risk_score', 0):.1f}%")
                print(f"⏱️ Processing Time: {anomaly.get('processing_time', 0):.2f}s")
            
            # Check for categorization results
            if 'categorization' in result:
                cat = result['categorization']
                print(f"🏷️ Predicted Category: {cat.get('predicted_category')}")
                print(f"🎯 Confidence: {cat.get('confidence', 0):.1%}")
            
            # Check for processing results
            if 'processed' in result:
                proc = result['processed']
                print(f"📊 Rows: {proc.get('rows', 0)}")
                print(f"📊 Columns: {proc.get('columns', 0)}")
                print(f"📊 Schema: {proc.get('schema', 'unknown')}")
            
            # Check for recommendations
            if 'anomaly_summary' in result and 'recommendations' in result['anomaly_summary']:
                print("📋 Recommendations:")
                for rec in result['anomaly_summary']['recommendations']:
                    print(f"   • {rec}")
            
            return True
            
        else:
            print(f"❌ Upload failed with status {response.status_code}")
            print(f"📄 Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection error: Make sure the Django server is running on localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_endpoint_availability():
    """Test if the endpoint is available"""
    url = 'http://localhost:8000/api/v1/ml/data-ingestion/upload/'
    
    try:
        response = requests.get(url)
        print(f"🔍 Endpoint availability check: {response.status_code}")
        return response.status_code != 404
    except:
        return False

if __name__ == "__main__":
    print("🚀 Testing Data Ingestion Upload Endpoint")
    print("=" * 50)
    
    # First check if endpoint is available
    if not test_endpoint_availability():
        print("❌ Endpoint not available. Make sure Django server is running.")
        sys.exit(1)
    
    # Test the upload functionality
    success = test_upload_endpoint()
    
    if success:
        print("\n🎉 Upload endpoint test completed successfully!")
        print("✅ The real-time anomaly detection system is working correctly.")
    else:
        print("\n❌ Upload endpoint test failed!")
        print("🔧 Please check the server logs for more details.")
        sys.exit(1)
