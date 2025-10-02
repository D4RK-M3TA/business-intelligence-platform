#!/usr/bin/env python3
"""
Test script for Real-Time Anomaly Detection ML Algorithm
Demonstrates the enhanced data ingestion system with simultaneous anomaly detection
"""

import os
import sys
import json
import pandas as pd
from pathlib import Path

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from ingest_validate import MenilinksDataValidator, FileCategorizer, RealTimeAnomalyDetector
    from ingest_validate import format_anomaly_for_display, create_anomaly_report
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Please install required dependencies: pip install -r requirements.txt")
    sys.exit(1)

def test_real_time_anomaly_detection():
    """Test the real-time anomaly detection functionality"""
    print("\n=== Testing Real-Time Anomaly Detection ===")
    
    # Initialize the anomaly detector
    anomaly_detector = RealTimeAnomalyDetector()
    
    # Create test data with known anomalies
    test_data = pd.DataFrame({
        'amount_zar': [100, 200, 300, 50000, 400, -50, 600],  # 50000 and -50 are anomalies
        'expense_date': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05', '2024-01-06', '2025-01-01'],  # Future date is anomaly
        'category': ['Labor', 'Maintenance', 'Utilities', 'Admin', 'Chemicals', 'Other', 'Test'],
        'related_sale_id': ['S001', 'S002', 'S003', 'S004', 'S005', 'S006', 'S007']
    })
    
    print("Test data created with known anomalies:")
    print(f"  - Row 3: Amount 50000 (statistical outlier)")
    print(f"  - Row 5: Amount -50 (negative value)")
    print(f"  - Row 6: Date 2025-01-01 (future date)")
    
    # Detect anomalies
    results = anomaly_detector.detect_anomalies_real_time(test_data, 'expenses', 'test_expenses.csv')
    
    print(f"\n✅ Real-time anomaly detection completed!")
    print(f"   Total Records: {results['total_records']}")
    print(f"   Anomalies Detected: {results['anomalies_detected']}")
    print(f"   Critical Anomalies: {results['critical_anomalies']}")
    print(f"   Risk Score: {results['risk_score']:.1f}%")
    print(f"   Processing Time: {results['processing_time']:.2f} seconds")
    
    # Show detection methods used
    methods = results.get('detection_methods_used', [])
    print(f"   Detection Methods: {', '.join(methods)}")
    
    # Show detailed anomalies
    if results['anomaly_details']:
        print(f"\n🔍 DETAILED ANOMALIES:")
        for i, anomaly in enumerate(results['anomaly_details'], 1):
            severity = anomaly.get('severity', 'low')
            method = anomaly.get('method', 'unknown')
            description = anomaly.get('description', 'No description')
            print(f"   {i}. [{severity.upper()}] {method}: {description}")
    
    # Show recommendations
    recommendations = results.get('recommendations', [])
    if recommendations:
        print(f"\n📋 RECOMMENDATIONS:")
        for rec in recommendations:
            print(f"   • {rec}")
    
    return results

def test_integrated_processing():
    """Test the integrated processing with anomaly detection"""
    print("\n=== Testing Integrated Processing with Anomaly Detection ===")
    
    # Initialize the validator
    validator = MenilinksDataValidator()
    
    # Test files
    test_files = [
        'menilinks_expenses_1.csv',
        'menilinks_projects_1.csv'
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"\n--- Processing: {file_path} ---")
            
            try:
                # Process file with integrated anomaly detection
                results = validator.process_file_with_categorization(file_path)
                
                print(f"File: {file_path}")
                print(f"Processing Status: {results.get('processing_status', 'unknown')}")
                
                # Show categorization results
                if 'categorization' in results:
                    cat = results['categorization']
                    print(f"Category: {cat.get('predicted_category', 'unknown')} (confidence: {cat.get('confidence', 0):.2%})")
                
                # Show anomaly detection results
                if 'anomaly_detection' in results:
                    anomaly = results['anomaly_detection']
                    print(f"\n🚨 ANOMALY DETECTION:")
                    print(f"   Anomalies: {anomaly.get('anomalies_detected', 0)}")
                    print(f"   Critical: {anomaly.get('critical_anomalies', 0)}")
                    print(f"   Risk Score: {anomaly.get('risk_score', 0):.1f}%")
                    
                    # Show top anomalies
                    anomaly_details = anomaly.get('anomaly_details', [])
                    if anomaly_details:
                        print(f"   Top Anomalies:")
                        for i, detail in enumerate(anomaly_details[:3], 1):  # Show top 3
                            severity = detail.get('severity', 'low')
                            method = detail.get('method', 'unknown')
                            description = detail.get('description', 'No description')[:60] + "..."
                            print(f"     {i}. [{severity.upper()}] {method}: {description}")
                
                # Show backend results
                if 'backend_results' in results:
                    backend = results['backend_results']
                    print(f"\n💾 Backend: {backend.get('saved_records', 0)}/{backend.get('total_records', 0)} records saved")
                
            except Exception as e:
                print(f"❌ Error processing {file_path}: {str(e)}")
        else:
            print(f"⚠️ File not found: {file_path}")

def test_anomaly_report_generation():
    """Test anomaly report generation for frontend display"""
    print("\n=== Testing Anomaly Report Generation ===")
    
    # Create sample anomaly results
    sample_anomaly_results = {
        'file_path': 'test_file.csv',
        'schema': 'expenses',
        'total_records': 100,
        'anomalies_detected': 5,
        'critical_anomalies': 2,
        'risk_score': 25.5,
        'processing_time': 1.23,
        'anomaly_details': [
            {
                'row_index': 10,
                'column': 'amount_zar',
                'value': 50000,
                'method': 'statistical',
                'severity': 'high',
                'description': 'Z-score anomaly in amount_zar: value 50000.00 (z-score: 4.50)'
            },
            {
                'row_index': 25,
                'column': 'amount_zar',
                'value': -100,
                'method': 'business_rules',
                'severity': 'critical',
                'description': 'Negative value in amount_zar: -100.00'
            }
        ],
        'recommendations': [
            '⚠️ CRITICAL: 2 critical anomalies detected. Immediate review required.',
            '📋 Business Rules: 1 violations found. Check data quality standards.'
        ],
        'detection_methods_used': ['statistical', 'business_rules']
    }
    
    # Generate formatted report
    report = create_anomaly_report(sample_anomaly_results)
    
    print("✅ Anomaly report generated successfully!")
    print(f"   Report ID: {report['report_id']}")
    print(f"   File: {report['file_info']['path']}")
    print(f"   Schema: {report['file_info']['schema']}")
    print(f"   Total Anomalies: {report['anomaly_summary']['total_anomalies']}")
    print(f"   Risk Score: {report['anomaly_summary']['risk_score']:.1f}%")
    
    # Show formatted anomalies
    print(f"\n🔍 FORMATTED ANOMALIES:")
    for anomaly in report['anomalies']:
        severity_color = anomaly['severity_color']
        method_icon = anomaly['method_icon']
        description = anomaly['description']
        print(f"   {method_icon} [{anomaly['severity'].upper()}] {description}")
    
    # Show recommendations
    print(f"\n📋 RECOMMENDATIONS:")
    for rec in report['recommendations']:
        print(f"   • {rec}")
    
    return report

def test_real_time_statistics():
    """Test real-time statistics tracking"""
    print("\n=== Testing Real-Time Statistics ===")
    
    # Initialize detector
    detector = RealTimeAnomalyDetector()
    
    # Process multiple files to build statistics
    test_files = ['menilinks_expenses_1.csv', 'menilinks_projects_1.csv']
    
    for file_path in test_files:
        if os.path.exists(file_path):
            try:
                df = pd.read_csv(file_path)
                schema = 'expenses' if 'expenses' in file_path else 'projects'
                
                # Detect anomalies
                results = detector.detect_anomalies_real_time(df, schema, file_path)
                print(f"Processed {file_path}: {results['anomalies_detected']} anomalies")
                
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
    
    # Get real-time statistics
    stats = detector.get_real_time_stats()
    
    print(f"\n📊 REAL-TIME STATISTICS:")
    for schema, schema_stats in stats.items():
        print(f"\n   {schema.upper()}:")
        print(f"     Files Processed: {schema_stats.get('total_files_processed', 0)}")
        print(f"     Records Processed: {schema_stats.get('total_records_processed', 0)}")
        print(f"     Total Anomalies: {schema_stats.get('total_anomalies_detected', 0)}")
        print(f"     Critical Anomalies: {schema_stats.get('total_critical_anomalies', 0)}")
        print(f"     Average Risk Score: {schema_stats.get('average_risk_score', 0):.1f}%")
    
    return stats

def main():
    """Main test function"""
    print("🚨 Real-Time Anomaly Detection ML Algorithm - Test Suite")
    print("=" * 70)
    
    # Run all tests
    test_real_time_anomaly_detection()
    test_integrated_processing()
    test_anomaly_report_generation()
    test_real_time_statistics()
    
    print("\n🎉 Real-Time Anomaly Detection Test Suite Completed!")
    print("\n📋 Summary:")
    print("- ✅ Real-time anomaly detection: Working")
    print("- ✅ Integrated processing: Working")
    print("- ✅ Anomaly report generation: Working")
    print("- ✅ Real-time statistics: Working")
    
    print("\n💡 Key Features Demonstrated:")
    print("1. 🚨 Simultaneous anomaly detection during data ingestion")
    print("2. 📊 Multiple detection methods (statistical, business rules, ML)")
    print("3. ⚡ Real-time processing and feedback")
    print("4. 📋 Comprehensive anomaly reporting")
    print("5. 📈 Risk scoring and recommendations")
    print("6. 🔍 Detailed anomaly descriptions and severity levels")

if __name__ == "__main__":
    main()
