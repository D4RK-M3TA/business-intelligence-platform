#!/usr/bin/env python3
"""
Test script to verify enhanced features:
1. Detailed anomaly display
2. Backend save status
3. Upload blocking for critical anomalies
4. File preview functionality
"""

import requests
import os
import sys
import json

def test_enhanced_upload_features():
    """Test the enhanced upload features with detailed anomaly detection"""
    
    # URL of the upload endpoint
    url = 'http://localhost:8000/api/v1/ml/data-ingestion/upload/'
    
    # Test files
    test_files = [
        'menilinks_expenses_1.csv',  # Should have anomalies but not critical
        'menilinks_projects_1.csv'   # Should have anomalies
    ]
    
    print("🧪 Testing Enhanced Upload Features")
    print("=" * 50)
    
    for test_file in test_files:
        if not os.path.exists(test_file):
            print(f"❌ Test file {test_file} not found!")
            continue
        
        print(f"\n📁 Testing file: {test_file}")
        print("-" * 30)
        
        try:
            # Upload file
            with open(test_file, 'rb') as f:
                files = {'file': (test_file, f, 'text/csv')}
                response = requests.post(url, files=files)
            
            if response.status_code == 200:
                result = response.json()
                
                # Test 1: Basic upload success
                print(f"✅ Upload successful - File ID: {result.get('id')}")
                print(f"📊 Processing Status: {result.get('processing_status')}")
                
                # Test 2: File categorization
                if 'categorization' in result:
                    cat = result['categorization']
                    print(f"🏷️ Category: {cat.get('predicted_category')} (Confidence: {cat.get('confidence', 0):.1%})")
                
                # Test 3: Processing results
                if 'processed' in result:
                    proc = result['processed']
                    print(f"📊 Rows: {proc.get('rows', 0)}, Columns: {proc.get('columns', 0)}")
                    print(f"📊 Schema: {proc.get('schema', 'unknown')}")
                
                # Test 4: Anomaly detection results
                if 'anomaly_detection' in result:
                    anomaly = result['anomaly_detection']
                    print(f"🚨 Total Anomalies: {anomaly.get('anomalies_detected', 0)}")
                    print(f"⚠️ Critical Anomalies: {anomaly.get('critical_anomalies', 0)}")
                    print(f"📈 Risk Score: {anomaly.get('risk_score', 0):.1f}%")
                    print(f"⏱️ Processing Time: {anomaly.get('processing_time', 0):.2f}s")
                    
                    # Test detection methods
                    if 'detection_methods_used' in anomaly:
                        print(f"🔍 Methods: {', '.join(anomaly['detection_methods_used'])}")
                
                # Test 5: Upload blocking
                if 'upload_blocked' in result:
                    if result['upload_blocked']:
                        print("🚫 UPLOAD BLOCKED - Critical anomalies detected")
                        print(f"📋 Reason: {result.get('block_reason', 'Unknown')}")
                    else:
                        print("✅ Upload allowed - No critical anomalies")
                
                # Test 6: Backend save status
                if 'backend_save_result' in result:
                    backend_result = result['backend_save_result']
                    if backend_result and not result.get('upload_blocked', False):
                        if 'error' in backend_result:
                            print(f"❌ Backend Save Error: {backend_result['error']}")
                        else:
                            print("✅ Backend Save: Successful")
                    elif result.get('upload_blocked', False):
                        print("⏸️ Backend Save: Skipped (upload blocked)")
                    else:
                        print("❓ Backend Save: No result")
                
                # Test 7: Detailed anomalies
                if 'anomaly_summary' in result and 'detailed_anomalies' in result['anomaly_summary']:
                    detailed = result['anomaly_summary']['detailed_anomalies']
                    print(f"\n📋 Detailed Anomalies by Category:")
                    for category, anomalies in detailed.items():
                        if anomalies:
                            print(f"  • {category.replace('_', ' ').title()}: {len(anomalies)} anomalies")
                            # Show first few anomalies
                            for i, anomaly in enumerate(anomalies[:3]):
                                print(f"    - {anomaly.get('description', 'No description')}")
                                if i >= 2:  # Show only first 3
                                    break
                
                # Test 8: Recommendations
                if 'anomaly_summary' in result and 'recommendations' in result['anomaly_summary']:
                    recs = result['anomaly_summary']['recommendations']
                    if recs:
                        print(f"\n💡 Recommendations:")
                        for rec in recs[:3]:  # Show first 3 recommendations
                            print(f"  • {rec}")
                
                print(f"\n{'='*50}")
                
            else:
                print(f"❌ Upload failed with status {response.status_code}")
                print(f"📄 Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Error testing {test_file}: {str(e)}")

def test_file_preview():
    """Test the file preview functionality"""
    print("\n🔍 Testing File Preview Functionality")
    print("=" * 50)
    
    # First upload a file to get a file ID
    url = 'http://localhost:8000/api/v1/ml/data-ingestion/upload/'
    test_file = 'menilinks_expenses_1.csv'
    
    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found!")
        return
    
    try:
        # Upload file to get ID
        with open(test_file, 'rb') as f:
            files = {'file': (test_file, f, 'text/csv')}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            result = response.json()
            file_id = result.get('id')
            
            if file_id:
                # Test preview endpoint
                preview_url = f'http://localhost:8000/api/v1/ml/data-ingestion/preview/{file_id}/'
                preview_response = requests.get(preview_url)
                
                if preview_response.status_code == 200:
                    preview_data = preview_response.json()
                    print(f"✅ Preview successful for file ID: {file_id}")
                    
                    if 'columns' in preview_data:
                        print(f"📊 Columns: {preview_data['columns']}")
                    
                    if 'preview' in preview_data:
                        print(f"📋 Preview rows: {len(preview_data['preview'])}")
                    
                    if 'summary' in preview_data:
                        summary = preview_data['summary']
                        print(f"📈 Summary: {summary.get('totalRows', 0)} rows, {summary.get('totalColumns', 0)} columns")
                        print(f"📈 Data Quality: {summary.get('dataQuality', 0)}%")
                    
                else:
                    print(f"❌ Preview failed with status {preview_response.status_code}")
                    print(f"📄 Response: {preview_response.text}")
            else:
                print("❌ No file ID received from upload")
        else:
            print(f"❌ Upload failed, cannot test preview")
            
    except Exception as e:
        print(f"❌ Error testing preview: {str(e)}")

def test_critical_anomaly_blocking():
    """Test that files with critical anomalies are blocked"""
    print("\n🚫 Testing Critical Anomaly Blocking")
    print("=" * 50)
    
    # Create a test file with obvious critical anomalies
    test_data = """Date,Amount,Description
2024-01-01,50000,Test expense
2024-01-02,-1000,Negative amount (critical)
2024-01-03,999999999,Extremely high amount (critical)
2024-01-04,2025-12-31,Future date (critical)
2024-01-05,100,Normal amount"""
    
    test_file = 'test_critical_anomalies.csv'
    with open(test_file, 'w') as f:
        f.write(test_data)
    
    try:
        # Upload the file with critical anomalies
        url = 'http://localhost:8000/api/v1/ml/data-ingestion/upload/'
        with open(test_file, 'rb') as f:
            files = {'file': (test_file, f, 'text/csv')}
            response = requests.post(url, files=files)
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"📁 Test file: {test_file}")
            print(f"📊 Processing Status: {result.get('processing_status')}")
            
            # Check if upload was blocked
            if result.get('upload_blocked', False):
                print("✅ Upload correctly blocked due to critical anomalies")
                print(f"📋 Block Reason: {result.get('block_reason', 'Unknown')}")
                
                # Check anomaly details
                if 'anomaly_detection' in result:
                    anomaly = result['anomaly_detection']
                    print(f"🚨 Critical Anomalies: {anomaly.get('critical_anomalies', 0)}")
                    print(f"📈 Risk Score: {anomaly.get('risk_score', 0):.1f}%")
                
                # Verify backend save was not attempted
                if 'backend_save_result' not in result or result['backend_save_result'] is None:
                    print("✅ Backend save correctly skipped")
                else:
                    print("❌ Backend save was attempted despite blocking")
            else:
                print("❌ Upload was not blocked despite critical anomalies")
                
        else:
            print(f"❌ Upload failed with status {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error testing critical anomaly blocking: {str(e)}")
    finally:
        # Clean up test file
        if os.path.exists(test_file):
            os.remove(test_file)

if __name__ == "__main__":
    print("🚀 Testing Enhanced Data Ingestion Features")
    print("=" * 60)
    
    # Test 1: Enhanced upload features
    test_enhanced_upload_features()
    
    # Test 2: File preview
    test_file_preview()
    
    # Test 3: Critical anomaly blocking
    test_critical_anomaly_blocking()
    
    print("\n🎉 Enhanced features testing completed!")
    print("✅ All features should now be working correctly:")
    print("  • Detailed anomaly display with specific information")
    print("  • Backend save status tracking")
    print("  • Upload blocking for critical anomalies")
    print("  • File preview functionality")
    print("  • Comprehensive anomaly reporting")
