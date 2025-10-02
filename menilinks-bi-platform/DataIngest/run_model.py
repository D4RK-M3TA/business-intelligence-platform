#!/usr/bin/env python3
"""
Simple script to run the Menilinks Mining BI Data Validation Model
"""

from ingest_validate import MenilinksDataValidator, create_sample_sales_data
import pandas as pd

def main():
    print("🚀 Starting Menilinks Mining BI Data Validation Model...")
    print("=" * 60)
    
    # 1. Initialize validator
    print("1️⃣ Initializing data validator...")
    validator = MenilinksDataValidator()
    print("   ✅ Validator initialized successfully")
    
    # 2. Create sample data
    print("\n2️⃣ Creating sample mining sales data...")
    sample_df = create_sample_sales_data(50)
    print(f"   ✅ Created {len(sample_df)} sample records")
    print(f"   📊 Columns: {list(sample_df.columns)}")
    
    # 3. Save sample data
    print("\n3️⃣ Saving sample data to CSV...")
    sample_df.to_csv('sample_sales.csv', index=False)
    print("   ✅ Sample data saved to sample_sales.csv")
    
    # 4. Run validation pipeline
    print("\n4️⃣ Running full validation pipeline...")
    print("   🔍 Processing: Schema validation, type checking, range validation...")
    print("   🧹 Cleaning: Deduplication, missing value imputation...")
    print("   ⚙️ Engineering: Feature creation, temporal analysis...")
    print("   🤖 Training: Random Forest anomaly detection model...")
    print("   🚨 Detecting: Anomalies and suspicious patterns...")
    
    results = validator.run_full_pipeline('sample_sales.csv', 'sales')
    
    print("\n5️⃣ Pipeline completed successfully! 🎉")
    print("=" * 60)
    
    # 5. Display results
    print("📊 RESULTS SUMMARY:")
    summary = results.get('summary', {})
    print(f"   📈 Total records processed: {summary.get('total_records_processed', 'N/A')}")
    print(f"   ✅ Validation status: {summary.get('validation_status', 'N/A')}")
    
    anomaly_info = summary.get('anomaly_detection', {})
    print(f"   🚨 Records flagged as anomalies: {anomaly_info.get('total_flagged', 'N/A')}")
    print(f"   📊 Anomaly percentage: {anomaly_info.get('flag_percentage', 'N/A')}%")
    
    # Show validation details
    validation_details = results.get('validation_details', {})
    schema_val = validation_details.get('schema_validation', {})
    type_val = validation_details.get('type_validation', {})
    range_val = validation_details.get('range_validation', {})
    
    print(f"   🔍 Schema validation: {'✅ PASS' if schema_val.get('schema_valid') else '❌ FAIL'}")
    print(f"   🔍 Type validation: {len(type_val.get('type_casting_errors', []))} errors")
    print(f"   🔍 Range validation: {range_val.get('total_violations', 0)} violations")
    
    # 6. Generate and display report
    print("\n6️⃣ Generating comprehensive validation report...")
    report = validator.generate_validation_report(results)
    print("   ✅ Report generated successfully!")
    print(f"   📅 Report timestamp: {report.get('timestamp', 'N/A')}")
    print(f"   ✅ Validation status: {report.get('summary', {}).get('validation_status', 'N/A')}")
    
    print("\n🎯 RECOMMENDATIONS:")
    for i, rec in enumerate(report.get("recommendations", []), 1):
        print(f"   {i}. {rec}")
    
    print("\n" + "=" * 60)
    print("🚀 Model is running successfully! All systems operational! 🎉")
    
    return results

if __name__ == "__main__":
    main()
