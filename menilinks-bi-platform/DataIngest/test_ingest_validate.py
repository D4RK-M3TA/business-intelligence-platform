"""
Unit Tests for Menilinks Mining BI Data Validation Module

Run with: pytest test_ingest_validate.py -v
"""

import pytest
import pandas as pd
import numpy as np
import tempfile
import os
from datetime import datetime, timedelta
from pathlib import Path

# Import the module to test
from ingest_validate import (
    MenilinksDataValidator,
    create_sample_sales_data,
    create_sample_expenses_data,
    create_sample_projects_data,
    SCHEMAS
)


class TestDataValidator:
    """Test class for MenilinksDataValidator"""
    
    def setup_method(self):
        """Set up test fixtures before each test method"""
        self.validator = MenilinksDataValidator()
        self.temp_dir = tempfile.mkdtemp()
        
        # Create sample data for testing
        self.sales_df = create_sample_sales_data(20)
        self.expenses_df = create_sample_expenses_data(20)
        self.projects_df = create_sample_projects_data(20)
        
        # Save sample data to temp files
        self.sales_csv = os.path.join(self.temp_dir, 'test_sales.csv')
        self.expenses_csv = os.path.join(self.temp_dir, 'test_expenses.csv')
        self.projects_csv = os.path.join(self.temp_dir, 'test_projects.csv')
        
        self.sales_df.to_csv(self.sales_csv, index=False)
        self.expenses_df.to_csv(self.expenses_csv, index=False)
        self.projects_df.to_csv(self.projects_csv, index=False)
    
    def teardown_method(self):
        """Clean up after each test method"""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_validator_initialization(self):
        """Test validator initialization"""
        assert self.validator.model is None
        assert self.validator.model_path == 'rf_validator.joblib'
        assert len(self.validator.validation_logs) == 0
        assert len(self.validator.label_encoders) == 0
    
    def test_csv_ingestion(self):
        """Test CSV file ingestion"""
        # Test successful ingestion
        df = self.validator.ingest_csv(self.sales_csv, 'sales')
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 20
        assert 'Sale_ID' in df.columns
        
        # Test with non-existent file
        with pytest.raises(FileNotFoundError):
            self.validator.ingest_csv('nonexistent.csv', 'sales')
    
    def test_schema_validation(self):
        """Test schema validation"""
        # Test valid schema
        result = self.validator.validate_schema(self.sales_df, 'sales')
        assert result['schema_valid'] is True
        assert len(result['missing_columns']) == 0
        
        # Test invalid schema
        invalid_df = self.sales_df.drop(columns=['Sale_ID'])
        result = self.validator.validate_schema(invalid_df, 'sales')
        assert result['schema_valid'] is False
        assert 'Sale_ID' in result['missing_columns']
        
        # Test unknown schema
        with pytest.raises(ValueError):
            self.validator.validate_schema(self.sales_df, 'unknown_schema')
    
    def test_type_validation(self):
        """Test data type validation and casting"""
        # Test successful type casting
        result = self.validator.validate_types(self.sales_df, 'sales')
        assert len(result['type_casting_errors']) == 0
        assert len(result['successful_casts']) > 0
        
        # Test with mixed data types
        mixed_df = self.sales_df.copy()
        mixed_df.loc[0, 'Quantity_tonnes'] = 'invalid_number'
        result = self.validator.validate_types(mixed_df, 'sales')
        assert result['problematic_rows'] > 0
    
    def test_range_validation(self):
        """Test range validation rules"""
        # Test valid ranges
        result = self.validator.validate_ranges(self.sales_df, 'sales')
        assert isinstance(result, dict)
        assert 'range_violations' in result
        
        # Test with out-of-range data
        outlier_df = self.sales_df.copy()
        outlier_df.loc[0, 'Quantity_tonnes'] = 50000  # Above max
        outlier_df.loc[1, 'Sale_Price_ZAR_per_tonne'] = 60000  # Above max
        
        result = self.validator.validate_ranges(outlier_df, 'sales')
        assert result['total_violations'] > 0
    
    def test_deduplication(self):
        """Test duplicate removal"""
        # Create duplicates
        df_with_dupes = pd.concat([self.sales_df, self.sales_df.head(3)], ignore_index=True)
        initial_count = len(df_with_dupes)
        
        df_clean, stats = self.validator.deduplicate(df_with_dupes, ['Sale_ID'])
        
        assert len(df_clean) < initial_count
        assert stats['duplicate_rows'] > 0
        assert stats['removed_rows'] > 0
        assert stats['final_rows'] == len(df_clean)
    
    def test_referential_integrity(self):
        """Test referential integrity checks"""
        # Test valid reference
        result = self.validator.referential_integrity_check(
            self.expenses_df, self.sales_df, 'Related_Sale_ID'
        )
        assert isinstance(result, dict)
        assert 'integrity_score' in result
        
        # Test with missing references
        invalid_expenses = self.expenses_df.copy()
        invalid_expenses.loc[0, 'Related_Sale_ID'] = 'INVALID_ID'
        
        result = self.validator.referential_integrity_check(
            invalid_expenses, self.sales_df, 'Related_Sale_ID'
        )
        assert result['orphaned_records'] > 0
    
    def test_missing_value_imputation(self):
        """Test missing value imputation"""
        # Create missing values
        df_with_missing = self.sales_df.copy()
        df_with_missing.loc[0:2, 'Quantity_tonnes'] = np.nan
        
        df_imputed, metadata = self.validator.impute_missing(df_with_missing, 'median')
        
        assert df_imputed['Quantity_tonnes'].isna().sum() == 0
        assert 'Quantity_tonnes' in metadata
        assert metadata['Quantity_tonnes']['strategy'] == 'median'
    
    def test_feature_engineering(self):
        """Test feature engineering"""
        df_features, feature_cols = self.validator.feature_engineering(self.sales_df, 'sales')
        
        assert len(df_features.columns) > len(self.sales_df.columns)
        assert len(feature_cols) > 0
        
        # Check for temporal features
        temporal_features = [col for col in feature_cols if 'day_of_week' in col or 'month' in col]
        assert len(temporal_features) > 0
        
        # Check for schema-specific features
        if 'revenue_per_tonne' in feature_cols:
            assert 'revenue_per_tonne' in df_features.columns
    
    def test_model_training(self):
        """Test Random Forest model training"""
        # Test training with sales data
        training_results = self.validator.train_rf_validator(self.sales_df, schema='sales')
        
        assert isinstance(training_results, dict)
        assert 'model_type' in training_results
        assert 'best_params' in training_results
        assert self.validator.model is not None
        
        # Test model saving and loading
        test_model_path = os.path.join(self.temp_dir, 'test_model.joblib')
        self.validator.save_model(self.validator.model, test_model_path)
        assert os.path.exists(test_model_path)
        
        # Test model loading
        new_validator = MenilinksDataValidator()
        new_validator.load_model(test_model_path)
        assert new_validator.model is not None
    
    def test_anomaly_detection(self):
        """Test anomaly detection"""
        # Train model first with engineered features
        df_features, feature_cols = self.validator.feature_engineering(self.sales_df, 'sales')
        self.validator.train_rf_validator(df_features, schema='sales')
        
        # Test anomaly detection on engineered DataFrame
        df_flagged, anomaly_results = self.validator.predict_and_flag(df_features)
        
        assert 'anomaly_score' in df_flagged.columns
        assert 'is_anomaly' in df_flagged.columns
        assert 'total_records' in anomaly_results
        assert 'flagged_records' in anomaly_results
        assert 'flag_percentage' in anomaly_results
    
    def test_validation_report_generation(self):
        """Test validation report generation"""
        # Create mock results
        mock_results = {
            'total_records': 100,
            'schema_validation': {'schema_valid': True, 'missing_columns': []},
            'type_validation': {'type_casting_errors': [], 'successful_casts': ['col1']},
            'range_validation': {'range_violations': [], 'total_violations': 0},
            'deduplication': {'removed_rows': 5},
            'referential_integrity': {'integrity_score': 0.95},
            'imputation': {'col1': {'strategy': 'median', 'missing_count': 10}},
            'anomaly_results': {'flagged_records': 3, 'flag_percentage': 3.0}
        }
        
        report = self.validator.generate_validation_report(mock_results)
        
        assert 'timestamp' in report
        assert 'summary' in report
        assert 'validation_details' in report
        assert 'recommendations' in report
        assert len(report['recommendations']) > 0
    
    def test_full_pipeline(self):
        """Test complete validation pipeline"""
        # Test pipeline with sales data
        results = self.validator.run_full_pipeline(self.sales_csv, 'sales')
        
        assert isinstance(results, dict)
        assert 'summary' in results
        assert 'validation_details' in results
        assert 'anomaly_detection' in results
        
        # Check that cleaned data was saved
        cleaned_path = self.sales_csv.replace('.csv', '_cleaned.csv')
        assert os.path.exists(cleaned_path)
        
        # Clean up
        if os.path.exists(cleaned_path):
            os.remove(cleaned_path)


class TestUtilityFunctions:
    """Test utility functions"""
    
    def test_sample_data_creation(self):
        """Test sample data creation functions"""
        # Test sales data
        sales_df = create_sample_sales_data(10)
        assert len(sales_df) == 10
        assert 'Sale_ID' in sales_df.columns
        assert 'Quantity_tonnes' in sales_df.columns
        
        # Test expenses data
        expenses_df = create_sample_expenses_data(10)
        assert len(expenses_df) == 10
        assert 'Expense_ID' in expenses_df.columns
        assert 'Amount_ZAR' in expenses_df.columns
        
        # Test projects data
        projects_df = create_sample_projects_data(10)
        assert len(projects_df) == 10
        assert 'Project_ID' in projects_df.columns
        assert 'Duration_Days' in projects_df.columns
    
    def test_sample_data_anomalies(self):
        """Test that sample data contains expected anomalies"""
        sales_df = create_sample_sales_data(50)
        
        # Check for anomalies
        assert sales_df['Quantity_tonnes'].max() > 10000  # Should have high outlier
        assert sales_df['Sale_Price_ZAR_per_tonne'].max() > 15000  # Should have high price outlier
        assert 0 in sales_df['Revenue_ZAR'].values  # Should have zero revenue


class TestErrorHandling:
    """Test error handling and edge cases"""
    
    def test_invalid_file_paths(self):
        """Test handling of invalid file paths"""
        validator = MenilinksDataValidator()
        
        with pytest.raises(FileNotFoundError):
            validator.ingest_csv('nonexistent.csv', 'sales')
    
    def test_invalid_schemas(self):
        """Test handling of invalid schema types"""
        validator = MenilinksDataValidator()
        df = pd.DataFrame({'col1': [1, 2, 3]})
        
        with pytest.raises(ValueError):
            validator.validate_schema(df, 'invalid_schema')
    
    def test_empty_dataframes(self):
        """Test handling of empty DataFrames"""
        validator = MenilinksDataValidator()
        empty_df = pd.DataFrame()
        
        # Should handle empty DataFrame gracefully
        result = validator.validate_schema(empty_df, 'sales')
        assert result['schema_valid'] is False
        assert len(result['missing_columns']) > 0
    
    def test_missing_model_for_prediction(self):
        """Test error when trying to predict without trained model"""
        validator = MenilinksDataValidator()
        df = pd.DataFrame({'col1': [1, 2, 3]})
        
        with pytest.raises(ValueError):
            validator.predict_and_flag(df)


class TestDataTypes:
    """Test data type handling"""
    
    def test_numeric_type_casting(self):
        """Test numeric data type casting"""
        validator = MenilinksDataValidator()

        # Test mixed numeric/string data
        mixed_df = pd.DataFrame({
            'numeric_col': ['1', '2.5', 'invalid', '3'],
            'date_col': ['2023-01-01', '2023-02-01', 'invalid_date', '2023-03-01']
        })

        # Test type validation with a valid schema
        result = validator.validate_types(mixed_df, 'sales')
        assert isinstance(result, dict)

    def test_date_parsing(self):
        """Test date parsing and validation"""
        validator = MenilinksDataValidator()

        # Test various date formats
        date_df = pd.DataFrame({
            'date_col': ['2023-01-01', '01/02/2023', '2023-03-01', 'invalid']
        })

        # This should handle date parsing gracefully with a valid schema
        result = validator.validate_types(date_df, 'sales')
        assert isinstance(result, dict)


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
