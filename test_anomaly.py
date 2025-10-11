#!/usr/bin/env python3

import os
import sys
import django
import pandas as pd

# Add the backend directory to Python path
backend_path = "/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend"
sys.path.append(backend_path)

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

# Now import the security validator
from security.data_validation import EnhancedDataValidator

# Test the flag anomaly file
file_path = "/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks_projects_flag_anomaly.csv"
df = pd.read_csv(file_path)

print("DataFrame columns:", df.columns.tolist())
print("DataFrame dtypes:")
for col in df.columns:
    print(f"  {col}: {df[col].dtype}")

# Check for boolean columns
for col in df.columns:
    if df[col].dtype == bool:
        print(f"Boolean column {col} has True values: {df[col].any()}")

# Test the security validator
validator = EnhancedDataValidator()
result = validator.validate_data_frame(df, 'project_data')

print(f"\nValidation result: {result}")
print(f"Validation errors: {validator.validation_errors}")
print(f"Validation warnings: {validator.validation_warnings}")


