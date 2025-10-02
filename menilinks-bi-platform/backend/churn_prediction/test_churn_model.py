#!/usr/bin/env python3
"""
Unit Tests for Customer Churn Prediction Module
Tests feature engineering, model training, and prediction functionality
"""

import unittest
import pandas as pd
import numpy as np
import tempfile
import os
import json
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

from churn_service import (
    ChurnConfig, 
    ChurnFeatureEngineer, 
    ChurnModel, 
    train, 
    predict_customers
)

class TestChurnConfig(unittest.TestCase):
    """Test configuration class"""
    
    def test_default_config(self):
        """Test default configuration values"""
        config = ChurnConfig()
        
        self.assertEqual(config.feature_window_days, 90)
        self.assertEqual(config.prediction_window_days, 30)
        self.assertEqual(config.churn_volume_threshold, 0.5)
        self.assertEqual(config.high_risk_threshold, 0.7)
        self.assertEqual(config.medium_risk_threshold, 0.4)
        self.assertEqual(config.random_state, 42)
    
    def test_custom_config(self):
        """Test custom configuration values"""
        config = ChurnConfig(
            feature_window_days=60,
            prediction_window_days=15,
            churn_volume_threshold=0.3,
            high_risk_threshold=0.8,
            medium_risk_threshold=0.5
        )
        
        self.assertEqual(config.feature_window_days, 60)
        self.assertEqual(config.prediction_window_days, 15)
        self.assertEqual(config.churn_volume_threshold, 0.3)
        self.assertEqual(config.high_risk_threshold, 0.8)
        self.assertEqual(config.medium_risk_threshold, 0.5)

class TestChurnFeatureEngineer(unittest.TestCase):
    """Test feature engineering functionality"""
    
    def setUp(self):
        """Set up test data"""
        self.config = ChurnConfig()
        self.feature_engineer = ChurnFeatureEngineer(self.config)
        
        # Create sample data
        dates = pd.date_range('2024-01-01', '2024-12-01', freq='D')
        self.sample_data = pd.DataFrame({
            'Sale_Date': np.random.choice(dates, 100),
            'Customer': np.random.choice(['Customer1', 'Customer2', 'Customer3'], 100),
            'Material_Status': np.random.choice(['Crushed', 'Uncrushed', 'Tailings'], 100),
            'Quantity_KG': np.random.uniform(1000, 10000, 100),
            'Sale_Price_per_KG': np.random.uniform(1000, 5000, 100),
            'Cost_Price_per_KG': np.random.uniform(500, 3000, 100),
            'Revenue': np.random.uniform(1000000, 50000000, 100),
            'Direct_Cost': np.random.uniform(500000, 25000000, 100),
            'Gross_Profit': np.random.uniform(100000, 10000000, 100),
            'Labor_Expense': np.random.uniform(100, 5000, 100),
            'Utilities_Expense': np.random.uniform(1000, 10000, 100),
            'Maintenance_Expense': np.random.uniform(500, 5000, 100),
            'Chemicals_Expense': np.random.uniform(500, 5000, 100),
            'Admin_Expense': np.random.uniform(100, 2000, 100),
            'Total_Expense': np.random.uniform(2000, 15000, 100),
            'Net_Profit': np.random.uniform(50000, 5000000, 100)
        })
    
    def test_create_target_variable(self):
        """Test target variable creation"""
        as_of_date = '2024-06-01'
        target_df = self.feature_engineer.create_target_variable(self.sample_data, as_of_date)
        
        # Check required columns
        required_cols = ['Customer', 'historical_volume', 'future_volume', 'volume_change_pct', 'churn_label']
        for col in required_cols:
            self.assertIn(col, target_df.columns)
        
        # Check data types
        self.assertTrue(target_df['churn_label'].dtype in [np.int64, np.int32])
        self.assertTrue(all(target_df['churn_label'].isin([0, 1])))
        
        # Check that all customers are present
        self.assertEqual(len(target_df), self.sample_data['Customer'].nunique())
    
    def test_engineer_features(self):
        """Test feature engineering"""
        as_of_date = '2024-06-01'
        features_df = self.feature_engineer.engineer_features(self.sample_data, as_of_date)
        
        # Check that features were created
        self.assertGreater(len(features_df.columns), 10)
        
        # Check required features
        required_features = [
            'Customer', 'days_since_last_purchase', 'orders_last_30d', 
            'orders_last_90d', 'revenue_last_30d', 'revenue_last_90d'
        ]
        for feature in required_features:
            self.assertIn(feature, features_df.columns)
        
        # Check data types
        self.assertTrue(features_df['days_since_last_purchase'].dtype in [np.int64, np.int32])
        self.assertTrue(features_df['orders_last_30d'].dtype in [np.int64, np.int32])
    
    def test_prepare_features(self):
        """Test feature preparation for modeling"""
        as_of_date = '2024-06-01'
        features_df = self.feature_engineer.engineer_features(self.sample_data, as_of_date)
        
        X, feature_cols = self.feature_engineer.prepare_features(features_df)
        
        # Check output shapes
        self.assertEqual(X.shape[0], len(features_df))
        self.assertGreater(X.shape[1], 0)
        self.assertEqual(len(feature_cols), X.shape[1])
        
        # Check that Customer column is excluded
        self.assertNotIn('Customer', feature_cols)
        
        # Check that features are scaled (mean close to 0, std close to 1)
        self.assertAlmostEqual(X.mean().mean(), 0, places=1)
        self.assertAlmostEqual(X.std().mean(), 1, places=1)

class TestChurnModel(unittest.TestCase):
    """Test churn prediction model"""
    
    def setUp(self):
        """Set up test data and model"""
        self.config = ChurnConfig()
        self.model = ChurnModel(self.config)
        
        # Create sample data
        dates = pd.date_range('2024-01-01', '2024-12-01', freq='D')
        self.sample_data = pd.DataFrame({
            'Sale_Date': np.random.choice(dates, 200),
            'Customer': np.random.choice(['Customer1', 'Customer2', 'Customer3', 'Customer4'], 200),
            'Material_Status': np.random.choice(['Crushed', 'Uncrushed', 'Tailings'], 200),
            'Quantity_KG': np.random.uniform(1000, 10000, 200),
            'Sale_Price_per_KG': np.random.uniform(1000, 5000, 200),
            'Cost_Price_per_KG': np.random.uniform(500, 3000, 200),
            'Revenue': np.random.uniform(1000000, 50000000, 200),
            'Direct_Cost': np.random.uniform(500000, 25000000, 200),
            'Gross_Profit': np.random.uniform(100000, 10000000, 200),
            'Labor_Expense': np.random.uniform(100, 5000, 200),
            'Utilities_Expense': np.random.uniform(1000, 10000, 200),
            'Maintenance_Expense': np.random.uniform(500, 5000, 200),
            'Chemicals_Expense': np.random.uniform(500, 5000, 200),
            'Admin_Expense': np.random.uniform(100, 2000, 200),
            'Total_Expense': np.random.uniform(2000, 15000, 200),
            'Net_Profit': np.random.uniform(50000, 5000000, 200)
        })
        
        # Save sample data to temporary file
        self.temp_data_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        self.sample_data.to_csv(self.temp_data_file.name, index=False)
        self.temp_data_file.close()
    
    def tearDown(self):
        """Clean up temporary files"""
        if hasattr(self, 'temp_data_file'):
            os.unlink(self.temp_data_file.name)
    
    def test_model_initialization(self):
        """Test model initialization"""
        self.assertIsNone(self.model.model)
        self.assertIsNone(self.model.feature_columns)
        self.assertEqual(self.model.model_version, "churn_rf_v1.0")
        self.assertIsNone(self.model.training_date)
    
    def test_model_training(self):
        """Test model training"""
        as_of_date = '2024-06-01'
        results = self.model.train(self.temp_data_file.name, as_of_date)
        
        # Check that model was trained
        self.assertIsNotNone(self.model.model)
        self.assertIsNotNone(self.model.feature_columns)
        self.assertIsNotNone(self.model.training_date)
        self.assertIsNotNone(self.model.explainer)
        
        # Check training results
        required_keys = ['model_version', 'training_date', 'final_auc', 'feature_importance']
        for key in required_keys:
            self.assertIn(key, results)
        
        # Check AUC score is reasonable
        self.assertGreater(results['final_auc'], 0.5)
        self.assertLess(results['final_auc'], 1.0)
    
    def test_model_save_load(self):
        """Test model saving and loading"""
        # Train model first
        as_of_date = '2024-06-01'
        self.model.train(self.temp_data_file.name, as_of_date)
        
        # Save model
        model_path = tempfile.NamedTemporaryFile(suffix='.joblib', delete=False).name
        scaler_path = tempfile.NamedTemporaryFile(suffix='.joblib', delete=False).name
        features_path = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
        
        try:
            self.model.save_model(model_path, scaler_path, features_path)
            
            # Create new model and load
            new_model = ChurnModel(self.config)
            new_model.load_model(model_path, scaler_path, features_path)
            
            # Check that model was loaded correctly
            self.assertIsNotNone(new_model.model)
            self.assertIsNotNone(new_model.feature_columns)
            self.assertEqual(new_model.model_version, self.model.model_version)
            
        finally:
            # Clean up
            for path in [model_path, scaler_path, features_path]:
                if os.path.exists(path):
                    os.unlink(path)
    
    def test_predict_customers(self):
        """Test customer prediction"""
        # Train model first
        as_of_date = '2024-06-01'
        self.model.train(self.temp_data_file.name, as_of_date)
        
        # Make predictions
        customer_ids = ['Customer1', 'Customer2']
        predictions = self.model.predict_customers(self.temp_data_file.name, customer_ids, as_of_date)
        
        # Check predictions
        self.assertEqual(len(predictions), len(customer_ids))
        
        for pred in predictions:
            # Check required fields
            required_fields = [
                'customer_id', 'churn_probability', 'risk_segment', 
                'top_drivers', 'recommendations', 'model_version', 'timestamp'
            ]
            for field in required_fields:
                self.assertIn(field, pred)
            
            # Check data types and ranges
            self.assertIsInstance(pred['churn_probability'], float)
            self.assertGreaterEqual(pred['churn_probability'], 0.0)
            self.assertLessEqual(pred['churn_probability'], 1.0)
            
            self.assertIn(pred['risk_segment'], ['High', 'Medium', 'Low'])
            
            self.assertIsInstance(pred['top_drivers'], list)
            self.assertIsInstance(pred['recommendations'], list)
    
    def test_generate_recommendations(self):
        """Test recommendation generation"""
        # Create sample customer data
        customer_data = pd.Series({
            'days_since_last_purchase': 45,
            'pct_change_volume_30d_vs_90d': -30,
            'avg_margin_per_kg_30d': 300,
            'customer_tenure_days': 60
        })
        
        # Create sample feature importance
        feature_importance = pd.DataFrame({
            'feature': ['days_since_last_purchase', 'pct_change_volume_30d_vs_90d'],
            'shap_value': [0.3, 0.2]
        })
        
        recommendations = self.model.generate_recommendations(customer_data, feature_importance)
        
        # Check recommendations
        self.assertIsInstance(recommendations, list)
        self.assertLessEqual(len(recommendations), 3)
        
        for rec in recommendations:
            required_fields = ['action', 'estimated_cost_zar', 'expected_recovered_revenue_zar', 'priority']
            for field in required_fields:
                self.assertIn(field, rec)
            
            self.assertIsInstance(rec['estimated_cost_zar'], (int, float))
            self.assertIsInstance(rec['expected_recovered_revenue_zar'], (int, float))
            self.assertIn(rec['priority'], ['High', 'Medium', 'Low'])

class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    def setUp(self):
        """Set up test data"""
        # Create more realistic test data
        dates = pd.date_range('2024-01-01', '2024-12-01', freq='D')
        customers = ['Customer1', 'Customer2', 'Customer3', 'Customer4', 'Customer5']
        
        data_list = []
        for customer in customers:
            # Create varying patterns for each customer
            if customer == 'Customer1':  # High volume, recent activity
                n_records = 50
                recent_dates = np.random.choice(dates[-60:], n_records)
            elif customer == 'Customer2':  # Medium volume, some activity
                n_records = 30
                recent_dates = np.random.choice(dates[-90:], n_records)
            elif customer == 'Customer3':  # Low volume, old activity
                n_records = 20
                recent_dates = np.random.choice(dates[-180:], n_records)
            else:  # Random pattern
                n_records = np.random.randint(10, 40)
                recent_dates = np.random.choice(dates, n_records)
            
            for date in recent_dates:
                data_list.append({
                    'Sale_Date': date,
                    'Customer': customer,
                    'Material_Status': np.random.choice(['Crushed', 'Uncrushed', 'Tailings']),
                    'Quantity_KG': np.random.uniform(1000, 10000),
                    'Sale_Price_per_KG': np.random.uniform(1000, 5000),
                    'Cost_Price_per_KG': np.random.uniform(500, 3000),
                    'Revenue': np.random.uniform(1000000, 50000000),
                    'Direct_Cost': np.random.uniform(500000, 25000000),
                    'Gross_Profit': np.random.uniform(100000, 10000000),
                    'Labor_Expense': np.random.uniform(100, 5000),
                    'Utilities_Expense': np.random.uniform(1000, 10000),
                    'Maintenance_Expense': np.random.uniform(500, 5000),
                    'Chemicals_Expense': np.random.uniform(500, 5000),
                    'Admin_Expense': np.random.uniform(100, 2000),
                    'Total_Expense': np.random.uniform(2000, 15000),
                    'Net_Profit': np.random.uniform(50000, 5000000)
                })
        
        self.sample_data = pd.DataFrame(data_list)
        
        # Save to temporary file
        self.temp_data_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        self.sample_data.to_csv(self.temp_data_file.name, index=False)
        self.temp_data_file.close()
    
    def tearDown(self):
        """Clean up temporary files"""
        if hasattr(self, 'temp_data_file'):
            os.unlink(self.temp_data_file.name)
    
    def test_full_pipeline(self):
        """Test the complete pipeline from training to prediction"""
        config = ChurnConfig()
        model = ChurnModel(config)
        
        # Train model
        as_of_date = '2024-06-01'
        results = model.train(self.temp_data_file.name, as_of_date)
        
        # Check training results
        self.assertGreater(results['final_auc'], 0.5)
        self.assertIn('feature_importance', results)
        
        # Make predictions
        customer_ids = ['Customer1', 'Customer2', 'Customer3']
        predictions = model.predict_customers(self.temp_data_file.name, customer_ids, as_of_date)
        
        # Check predictions
        self.assertEqual(len(predictions), len(customer_ids))
        
        # Check that predictions are reasonable
        for pred in predictions:
            self.assertIn(pred['customer_id'], customer_ids)
            self.assertGreaterEqual(pred['churn_probability'], 0.0)
            self.assertLessEqual(pred['churn_probability'], 1.0)
            self.assertIn(pred['risk_segment'], ['High', 'Medium', 'Low'])
    
    def test_train_function(self):
        """Test the train function"""
        # Mock the data file path
        with patch('churn_service.ChurnModel.train') as mock_train:
            mock_train.return_value = {
                'model_version': 'test_v1.0',
                'final_auc': 0.85,
                'training_date': '2024-01-01T00:00:00'
            }
            
            model, results = train()
            
            # Check that train was called
            mock_train.assert_called_once()
            
            # Check results
            self.assertIn('model_version', results)
            self.assertIn('final_auc', results)
    
    def test_predict_customers_function(self):
        """Test the predict_customers function"""
        # Mock model loading and prediction
        with patch('churn_service.ChurnModel.load_model'), \
             patch('churn_service.ChurnModel.predict_customers') as mock_predict:
            
            mock_predict.return_value = [
                {
                    'customer_id': 'Customer1',
                    'churn_probability': 0.8,
                    'risk_segment': 'High',
                    'top_drivers': [],
                    'recommendations': [],
                    'model_version': 'test_v1.0',
                    'timestamp': '2024-01-01T00:00:00'
                }
            ]
            
            predictions = predict_customers(['Customer1'], '2024-06-01')
            
            # Check that predict was called
            mock_predict.assert_called_once()
            
            # Check results
            self.assertEqual(len(predictions), 1)
            self.assertEqual(predictions[0]['customer_id'], 'Customer1')

if __name__ == '__main__':
    # Run tests
    unittest.main(verbosity=2)
