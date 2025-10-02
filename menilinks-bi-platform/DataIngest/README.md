# Menilinks BI Platform - Enhanced Data Ingestion and Validation System

## Overview

The Enhanced Data Ingestion and Validation System is a comprehensive solution for processing CSV and PDF files in the Menilinks Mining BI Platform. It automatically categorizes files into sales, expenses, and project categories, validates data quality, detects anomalies using ML models, and integrates seamlessly with the Django backend.

## Features

### 🔍 **Automatic File Categorization**
- **Smart Detection**: Analyzes filenames, column headers, and content to automatically categorize files
- **Multiple Categories**: Supports sales, expenses, and projects categorization
- **Confidence Scoring**: Provides confidence levels for categorization decisions
- **Evidence Tracking**: Shows reasoning behind categorization decisions

### 📊 **Data Validation**
- **Schema Validation**: Validates data against predefined schemas for each category
- **Type Checking**: Ensures data types match expected formats
- **Range Validation**: Validates numerical values against business rules
- **Referential Integrity**: Checks relationships between datasets

### 🤖 **ML-Powered Anomaly Detection**
- **Random Forest Models**: Uses ensemble learning for robust anomaly detection
- **Feature Engineering**: Creates relevant features for mining business data
- **Anomaly Scoring**: Provides confidence scores for flagged records
- **Explainable AI**: Generates explanations for detected anomalies

### 🔗 **Django Backend Integration**
- **Seamless Integration**: Automatically saves validated data to Django models
- **Transaction Safety**: Uses database transactions for data integrity
- **Error Handling**: Comprehensive error tracking and reporting
- **User Management**: Links uploaded data to specific users

### 📄 **PDF Processing**
- **Text Extraction**: Extracts text from PDF invoices and documents
- **Structured Data**: Uses regex patterns to extract key information
- **Content Analysis**: Analyzes PDF content for categorization
- **Invoice Parsing**: Extracts invoice numbers, amounts, dates, and customer information

## File Types Supported

### CSV Files
- **Sales Data**: Customer sales, revenue, pricing information
- **Expenses Data**: Operational costs, labor, maintenance, utilities
- **Projects Data**: Task tracking, load counts, material status, costs

### PDF Files
- **Invoices**: Extract structured invoice data
- **Reports**: Process mining operation reports
- **Documents**: General document text extraction

## Installation

1. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

2. **Setup Django Environment**:
```bash
cd ../backend
python manage.py migrate
python manage.py createsuperuser
```

3. **Configure Environment Variables**:
```bash
cp ../env.example .env
# Edit .env with your database and Django settings
```

## Usage

### Basic Usage

```python
from ingest_validate import MenilinksDataValidator, FileCategorizer

# Initialize the system
validator = MenilinksDataValidator()
categorizer = FileCategorizer()

# Process a file with automatic categorization
results = validator.process_file_with_categorization('path/to/your/file.csv')

print(f"Category: {results['categorization']['predicted_category']}")
print(f"Confidence: {results['categorization']['confidence']:.2%}")
print(f"Processing Status: {results['processing_status']}")
```

### Advanced Usage

```python
# Process multiple files
files = ['sales_data.csv', 'expenses_report.csv', 'project_tasks.csv']

for file_path in files:
    results = validator.process_file_with_categorization(file_path, user_id=1)
    
    if results['processing_status'] == 'completed':
        print(f"✅ {file_path}: {results['backend_results']['saved_records']} records saved")
    else:
        print(f"❌ {file_path}: {results.get('error', 'Unknown error')}")

# Manual categorization
categorization = categorizer.categorize_file('unknown_file.csv')
print(f"Predicted: {categorization['predicted_category']}")
print(f"Evidence: {categorization['evidence']}")
```

### Command Line Usage

```bash
# Run the demo with test files
python ingest_validate.py

# Process specific files
python -c "
from ingest_validate import MenilinksDataValidator
validator = MenilinksDataValidator()
results = validator.process_file_with_categorization('menilinks_projects_1.csv')
print(results)
"
```

## Data Schemas

### Sales Schema
```python
{
    'required_columns': [
        'Sale_ID', 'Sale_Date', 'Customer', 'Region', 'Material_Status',
        'Quantity_tonnes', 'Sale_Price_ZAR_per_tonne', 'Revenue_ZAR'
    ],
    'validation_rules': {
        'Quantity_tonnes': {'min': 0, 'max': 10000},
        'Sale_Price_ZAR_per_tonne': {'min': 100, 'max': 50000},
        'Revenue_ZAR': {'min': 0, 'max': 500000000}
    }
}
```

### Expenses Schema
```python
{
    'required_columns': [
        'Expense_ID', 'Expense_Date', 'Category', 'Amount_ZAR',
        'Related_Sale_ID', 'Notes'
    ],
    'validation_rules': {
        'Amount_ZAR': {'min': 0, 'max': 1000000}
    }
}
```

### Projects Schema
```python
{
    'required_columns': [
        'Project_ID', 'Task_Type', 'Load_Count', 'Material_Status',
        'Start_Date', 'End_Date', 'Duration_Days',
        'Estimated_Cost_ZAR', 'Actual_Cost_ZAR'
    ],
    'validation_rules': {
        'Load_Count': {'min': 1, 'max': 100},
        'Duration_Days': {'min': 1, 'max': 365},
        'Estimated_Cost_ZAR': {'min': 0, 'max': 1000000},
        'Actual_Cost_ZAR': {'min': 0, 'max': 1000000}
    }
}
```

## Django Backend Integration

The system automatically saves validated data to the following Django models:

### Sales Data → `sales.models.Sale`
- Customer information
- Sales transactions
- Revenue tracking

### Expenses Data → `projects.models.Expense`
- Operational costs
- Category tracking
- Vendor information

### Projects Data → `projects.models.Project`
- Project management
- Task tracking
- Cost management

## ML Model Training

### Automatic Training
```python
# Train models automatically during validation
validator = MenilinksDataValidator()
results = validator.run_full_pipeline('data.csv', 'sales')
# Models are automatically trained and saved
```

### Manual Training
```python
# Train models manually
df = pd.read_csv('training_data.csv')
training_results = validator.train_rf_validator(df, target_column='Revenue_ZAR', schema='sales')
print(f"Model trained with F1 score: {training_results['f1_score']:.3f}")
```

## Anomaly Detection

### Detection Methods
1. **Supervised Learning**: When target variables are available
2. **Unsupervised Learning**: Using derived targets and residuals
3. **Feature-based Detection**: Using engineered features

### Configuration
```python
# Adjust anomaly detection sensitivity
df_flagged, results = validator.predict_and_flag(df, threshold=0.95)
# Higher threshold = more sensitive detection
```

## Error Handling

### Common Issues
1. **Schema Mismatch**: File doesn't match expected schema
2. **Data Type Errors**: Invalid data types in columns
3. **Missing Values**: Required fields are empty
4. **Range Violations**: Values outside business rules

### Error Recovery
```python
try:
    results = validator.process_file_with_categorization(file_path)
except Exception as e:
    logger.error(f"Processing failed: {e}")
    # Handle error appropriately
```

## Performance Optimization

### Large Files
- **Chunked Processing**: Process large files in chunks
- **Memory Management**: Efficient memory usage for large datasets
- **Parallel Processing**: Use multiple cores for validation

### Database Optimization
- **Batch Inserts**: Insert records in batches
- **Transaction Management**: Use transactions for data integrity
- **Index Optimization**: Ensure proper database indexing

## Monitoring and Logging

### Log Levels
- **INFO**: General processing information
- **WARNING**: Data quality issues
- **ERROR**: Processing failures
- **DEBUG**: Detailed debugging information

### Log Files
- `menilinks_validation.log`: Main validation log
- Django logs: Backend integration logs

## Testing

### Unit Tests
```bash
pytest test_ingest_validate.py
```

### Integration Tests
```bash
# Test with sample data
python ingest_validate.py
```

### Performance Tests
```bash
# Test with large datasets
python -c "
import time
from ingest_validate import MenilinksDataValidator
validator = MenilinksDataValidator()
start = time.time()
results = validator.process_file_with_categorization('large_file.csv')
print(f'Processing time: {time.time() - start:.2f} seconds')
"
```

## Configuration

### Environment Variables
```bash
# Database configuration
DATABASE_URL=sqlite:///db.sqlite3

# Django settings
SECRET_KEY=your-secret-key
DEBUG=True

# ML model settings
MODEL_PATH=rf_validator.joblib
```

### Custom Schemas
```python
# Add custom validation schemas
CUSTOM_SCHEMAS = {
    'custom_data': {
        'required_columns': ['ID', 'Value', 'Category'],
        'validation_rules': {'Value': {'min': 0, 'max': 1000}}
    }
}
```

## Troubleshooting

### Common Problems

1. **Django Import Errors**
   - Ensure Django is properly configured
   - Check PYTHONPATH includes backend directory

2. **PDF Processing Issues**
   - Install pdfplumber: `pip install pdfplumber`
   - Check PDF file integrity

3. **ML Model Errors**
   - Ensure sufficient training data
   - Check feature engineering pipeline

4. **Database Connection Issues**
   - Verify database configuration
   - Check Django migrations

### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)
# Run processing to see detailed logs
```

## Contributing

1. **Fork the repository**
2. **Create a feature branch**
3. **Make your changes**
4. **Add tests**
5. **Submit a pull request**

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

---

**Version**: 2.0.0  
**Last Updated**: 2024  
**Author**: ML Engineer Team
