"""
Menilinks Mining BI - Fast Machine Learning Module
Optimized What-If Analysis & Scenario Planning using Random Forest

This module provides:
1. Fast data preprocessing and feature engineering
2. Optimized Random Forest models for Net Profit and Project Duration prediction
3. What-If scenario simulation functionality
4. Fast model training with reduced complexity
5. JSON output formatting for frontend integration
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, RandomizedSearchCV
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from sklearn.pipeline import Pipeline
import joblib
import json
import warnings
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MenilinksMLModuleFast:
    """
    Fast version of Menilinks Mining BI Machine Learning operations
    """
    
    def __init__(self, data_dir='.'):
        """
        Initialize the fast ML module
        
        Args:
            data_dir (str): Directory containing the CSV data files
        """
        self.data_dir = data_dir
        self.profit_model = None
        self.duration_model = None
        self.profit_scaler = StandardScaler()
        self.duration_scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names_profit = []
        self.feature_names_duration = []
        self.profit_metrics = {}
        self.duration_metrics = {}
        
        # Load and preprocess data
        self.load_data()
        self.preprocess_data()
        
    def load_data(self):
        """Load all CSV data files"""
        try:
            logger.info("Loading data files...")
            
            # Load chrome ore prices
            self.chrome_prices = pd.read_csv(f'{self.data_dir}/menilinks_chrome_ore_prices.csv')
            self.chrome_prices['Date'] = pd.to_datetime(self.chrome_prices['Date'])
            
            # Load project data
            self.project_data = pd.read_csv(f'{self.data_dir}/menilinks_project_data.csv')
            self.project_data['Start_Date'] = pd.to_datetime(self.project_data['Start_Date'])
            self.project_data['End_Date'] = pd.to_datetime(self.project_data['End_Date'])
            
            # Load profit and expense data
            self.profit_data = pd.read_csv(f'{self.data_dir}/menilinks_combined_profit_expense_data_augmented.csv')
            self.profit_data['Sale_Date'] = pd.to_datetime(self.profit_data['Sale_Date'])
            
            logger.info(f"Loaded {len(self.chrome_prices)} chrome price records")
            logger.info(f"Loaded {len(self.project_data)} project records")
            logger.info(f"Loaded {len(self.profit_data)} profit/expense records")
            
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise
    
    def preprocess_data(self):
        """Fast preprocessing and merge all datasets"""
        try:
            logger.info("Preprocessing data...")
            
            # Create a comprehensive dataset by merging all sources
            self.combined_data = self.create_combined_dataset()
            
            # Fast feature engineering
            self.combined_data = self.engineer_features_fast()
            
            # Handle missing values
            self.combined_data = self.handle_missing_values()
            
            # Remove outliers (less aggressive)
            self.combined_data = self.remove_outliers_fast()
            
            logger.info(f"Preprocessed data shape: {self.combined_data.shape}")
            
        except Exception as e:
            logger.error(f"Error preprocessing data: {str(e)}")
            raise
    
    def create_combined_dataset(self):
        """Create a comprehensive dataset by merging all data sources"""
        
        # Start with profit data as base
        combined = self.profit_data.copy()
        
        # Add chrome price data (closest date match)
        combined['Sale_Date_clean'] = combined['Sale_Date'].dt.date
        chrome_prices_clean = self.chrome_prices.copy()
        chrome_prices_clean['Date_clean'] = chrome_prices_clean['Date'].dt.date
        
        # Merge with chrome prices (closest date)
        combined = combined.merge(
            chrome_prices_clean[['Date_clean', 'Chrome_Ore_Price_ZAR_per_tonne']], 
            left_on='Sale_Date_clean', 
            right_on='Date_clean', 
            how='left'
        )
        
        # Add project data features (simplified aggregation)
        project_features = self.project_data.groupby(['Material_Status']).agg({
            'Duration_Days': 'mean',
            'Cost_ZAR': 'mean',
            'Load_Count': 'mean'
        }).reset_index()
        
        project_features.columns = ['Material_Status', 'Project_Duration_mean', 'Project_Cost_mean', 'Project_Load_mean']
        
        combined = combined.merge(project_features, on='Material_Status', how='left')
        
        # Add time-based features
        combined['Year'] = combined['Sale_Date'].dt.year
        combined['Month'] = combined['Sale_Date'].dt.month
        combined['Quarter'] = combined['Sale_Date'].dt.quarter
        
        # Calculate essential financial metrics
        combined['Profit_Margin'] = (combined['Net_Profit'] / combined['Revenue']) * 100
        combined['Cost_Margin'] = (combined['Total_Expense'] / combined['Revenue']) * 100
        
        # Clean up temporary columns
        combined = combined.drop(['Sale_Date_clean', 'Date_clean'], axis=1)
        
        return combined
    
    def engineer_features_fast(self):
        """Fast feature engineering with essential features only"""
        
        data = self.combined_data.copy()
        
        # Customer-based features (simplified)
        customer_stats = data.groupby('Customer').agg({
            'Net_Profit': 'mean',
            'Revenue': 'mean'
        }).reset_index()
        
        customer_stats.columns = ['Customer', 'Customer_Net_Profit_mean', 'Customer_Revenue_mean']
        
        data = data.merge(customer_stats, on='Customer', how='left')
        
        # Material status features (simplified)
        material_stats = data.groupby('Material_Status').agg({
            'Net_Profit': 'mean',
            'Sale_Price_per_KG': 'mean'
        }).reset_index()
        
        material_stats.columns = ['Material_Status', 'Material_Net_Profit_mean', 'Material_Sale_Price_mean']
        
        data = data.merge(material_stats, on='Material_Status', how='left')
        
        # Essential price features
        data['Price_Ratio'] = data['Sale_Price_per_KG'] / data['Cost_Price_per_KG']
        data['Chrome_Price_Ratio'] = data['Chrome_Ore_Price_ZAR_per_tonne'] / data['Sale_Price_per_KG']
        
        return data
    
    def handle_missing_values(self):
        """Fast handling of missing values"""
        
        data = self.combined_data.copy()
        
        # Fill missing chrome prices with forward fill
        data['Chrome_Ore_Price_ZAR_per_tonne'] = data['Chrome_Ore_Price_ZAR_per_tonne'].ffill().bfill()
        
        # Fill missing values with median for numeric columns
        numeric_cols = data.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            data[col] = data[col].fillna(data[col].median())
        
        # Fill any remaining missing values with 0
        data = data.fillna(0)
        
        return data
    
    def remove_outliers_fast(self, threshold=2.5):
        """Fast outlier removal using IQR method with less aggressive threshold"""
        
        data = self.combined_data.copy()
        
        # Remove outliers from key numerical columns only
        key_cols = ['Net_Profit', 'Revenue', 'Sale_Price_per_KG', 'Cost_Price_per_KG']
        
        initial_count = len(data)
        
        for col in key_cols:
            if col in data.columns:
                Q1 = data[col].quantile(0.25)
                Q3 = data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                
                data = data[(data[col] >= lower_bound) & (data[col] <= upper_bound)]
        
        removed_count = initial_count - len(data)
        logger.info(f"Removed {removed_count} outliers ({removed_count/initial_count*100:.2f}%)")
        
        return data
    
    def prepare_profit_model_data(self):
        """Prepare data for Net Profit prediction model (simplified features)"""
        
        # Select essential features for profit prediction
        profit_features = [
            'Sale_Price_per_KG', 'Cost_Price_per_KG', 'Quantity_KG',
            'Labor_Expense', 'Utilities_Expense', 'Maintenance_Expense',
            'Chemicals_Expense', 'Admin_Expense', 'Total_Expense',
            'Revenue', 'Gross_Profit', 'Direct_Cost',
            'Chrome_Ore_Price_ZAR_per_tonne', 'Profit_Margin', 'Cost_Margin',
            'Price_Ratio', 'Chrome_Price_Ratio',
            'Year', 'Month', 'Quarter'
        ]
        
        # Add project features
        project_cols = [col for col in self.combined_data.columns if col.startswith('Project_')]
        profit_features.extend(project_cols)
        
        # Add customer features
        customer_cols = [col for col in self.combined_data.columns if col.startswith('Customer_')]
        profit_features.extend(customer_cols)
        
        # Add material features
        material_cols = [col for col in self.combined_data.columns if col.startswith('Material_')]
        profit_features.extend(material_cols)
        
        # Filter available features and ensure they are numeric
        available_features = []
        for col in profit_features:
            if col in self.combined_data.columns and self.combined_data[col].dtype in ['int64', 'float64']:
                available_features.append(col)
        
        X = self.combined_data[available_features]
        y = self.combined_data['Net_Profit']
        
        self.feature_names_profit = available_features
        
        return X, y
    
    def prepare_duration_model_data(self):
        """Prepare data for Project Duration prediction model (simplified)"""
        
        # Create duration prediction dataset
        duration_data = self.combined_data.copy()
        
        # Calculate synthetic duration based on quantity and complexity
        duration_data['Synthetic_Duration'] = (
            duration_data['Quantity_KG'] * 0.001 +  # Base duration from quantity
            (duration_data['Material_Status'] == 'Crushed').astype(int) * 2 +  # Crushed takes longer
            (duration_data['Material_Status'] == 'Tailings').astype(int) * 1.5 +  # Tailings moderate
            duration_data['Total_Expense'] * 0.00001 +  # Higher expense = more complex = longer
            np.random.normal(0, 1, len(duration_data))  # Add some randomness
        )
        
        # Ensure positive duration
        duration_data['Synthetic_Duration'] = np.maximum(duration_data['Synthetic_Duration'], 1)
        
        # Select essential features for duration prediction
        duration_features = [
            'Quantity_KG', 'Sale_Price_per_KG', 'Cost_Price_per_KG',
            'Labor_Expense', 'Utilities_Expense', 'Maintenance_Expense',
            'Chemicals_Expense', 'Admin_Expense', 'Total_Expense',
            'Chrome_Ore_Price_ZAR_per_tonne', 'Year', 'Month', 'Quarter'
        ]
        
        # Add project features
        project_cols = [col for col in duration_data.columns if col.startswith('Project_')]
        duration_features.extend(project_cols)
        
        # Add customer features
        customer_cols = [col for col in duration_data.columns if col.startswith('Customer_')]
        duration_features.extend(customer_cols)
        
        # Add material features
        material_cols = [col for col in duration_data.columns if col.startswith('Material_')]
        duration_features.extend(material_cols)
        
        # Filter available features and ensure they are numeric
        available_features = []
        for col in duration_features:
            if col in duration_data.columns and duration_data[col].dtype in ['int64', 'float64']:
                available_features.append(col)
        
        X = duration_data[available_features]
        y = duration_data['Synthetic_Duration']
        
        self.feature_names_duration = available_features
        
        return X, y
    
    def train_profit_model(self):
        """Train Random Forest model for Net Profit prediction (fast version)"""
        
        try:
            logger.info("Training Net Profit prediction model (fast)...")
            
            X, y = self.prepare_profit_model_data()
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.profit_scaler.fit_transform(X_train)
            X_test_scaled = self.profit_scaler.transform(X_test)
            
            # Fast parameter grid (reduced complexity)
            param_grid = {
                'n_estimators': [50, 100],  # Reduced from [50, 100, 200]
                'max_depth': [10, 20],     # Reduced from [10, 20, 30, None]
                'min_samples_split': [2, 5], # Reduced from [2, 5, 10]
                'min_samples_leaf': [1, 2], # Reduced from [1, 2, 4]
                'random_state': [42]
            }
            
            # Initialize Random Forest
            rf = RandomForestRegressor()
            
            # Use RandomizedSearchCV instead of GridSearchCV for speed
            random_search = RandomizedSearchCV(
                rf, param_grid, n_iter=8, cv=3, scoring='neg_mean_squared_error', 
                n_jobs=-1, random_state=42
            )
            random_search.fit(X_train_scaled, y_train)
            
            # Get best model
            self.profit_model = random_search.best_estimator_
            
            # Make predictions
            y_pred = self.profit_model.predict(X_test_scaled)
            
            # Calculate metrics
            self.profit_metrics = {
                'r2_score': r2_score(y_test, y_pred),
                'mse': mean_squared_error(y_test, y_pred),
                'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
                'mae': mean_absolute_error(y_test, y_pred),
                'best_params': random_search.best_params_
            }
            
            logger.info(f"Profit model R² Score: {self.profit_metrics['r2_score']:.4f}")
            logger.info(f"Profit model RMSE: {self.profit_metrics['rmse']:.2f}")
            
        except Exception as e:
            logger.error(f"Error training profit model: {str(e)}")
            raise
    
    def train_duration_model(self):
        """Train Random Forest model for Project Duration prediction (fast version)"""
        
        try:
            logger.info("Training Project Duration prediction model (fast)...")
            
            X, y = self.prepare_duration_model_data()
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.duration_scaler.fit_transform(X_train)
            X_test_scaled = self.duration_scaler.transform(X_test)
            
            # Fast parameter grid (reduced complexity)
            param_grid = {
                'n_estimators': [50, 100],  # Reduced from [50, 100, 200]
                'max_depth': [10, 20],     # Reduced from [10, 20, 30, None]
                'min_samples_split': [2, 5], # Reduced from [2, 5, 10]
                'min_samples_leaf': [1, 2], # Reduced from [1, 2, 4]
                'random_state': [42]
            }
            
            # Initialize Random Forest
            rf = RandomForestRegressor()
            
            # Use RandomizedSearchCV instead of GridSearchCV for speed
            random_search = RandomizedSearchCV(
                rf, param_grid, n_iter=8, cv=3, scoring='neg_mean_squared_error', 
                n_jobs=-1, random_state=42
            )
            random_search.fit(X_train_scaled, y_train)
            
            # Get best model
            self.duration_model = random_search.best_estimator_
            
            # Make predictions
            y_pred = self.duration_model.predict(X_test_scaled)
            
            # Calculate metrics
            self.duration_metrics = {
                'r2_score': r2_score(y_test, y_pred),
                'mse': mean_squared_error(y_test, y_pred),
                'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
                'mae': mean_absolute_error(y_test, y_pred),
                'best_params': random_search.best_params_
            }
            
            logger.info(f"Duration model R² Score: {self.duration_metrics['r2_score']:.4f}")
            logger.info(f"Duration model RMSE: {self.duration_metrics['rmse']:.2f}")
            
        except Exception as e:
            logger.error(f"Error training duration model: {str(e)}")
            raise
    
    def train_models(self):
        """Train both profit and duration models (fast version)"""
        self.train_profit_model()
        self.train_duration_model()
    
    def simulate_what_if_change(self, base_scenario, changes):
        """
        Simulate what-if scenarios with variable changes
        
        Args:
            base_scenario (dict): Base scenario parameters
            changes (dict): Dictionary of changes to apply (e.g., {'Labor_Expense': 0.2} for 20% increase)
        
        Returns:
            dict: Predicted values for the new scenario
        """
        
        try:
            # Create base scenario data
            base_data = self.create_scenario_data(base_scenario)
            
            # Apply changes
            modified_data = base_data.copy()
            for variable, change_factor in changes.items():
                if variable in modified_data.columns:
                    if isinstance(change_factor, str) and change_factor.endswith('%'):
                        # Handle percentage changes
                        percentage = float(change_factor.rstrip('%'))
                        change_multiplier = 1 + (percentage / 100)
                        modified_data[variable] = modified_data[variable] * change_multiplier
                    else:
                        # Handle absolute changes
                        modified_data[variable] = modified_data[variable] * (1 + change_factor)
            
            # Recalculate derived features
            modified_data = self.recalculate_derived_features(modified_data)
            
            # Prepare features for prediction
            profit_features = [col for col in self.feature_names_profit if col in modified_data.columns]
            duration_features = [col for col in self.feature_names_duration if col in modified_data.columns]
            
            # Make predictions
            profit_pred = self.predict_profit(modified_data[profit_features])
            duration_pred = self.predict_duration(modified_data[duration_features])
            
            # Calculate total cost
            total_cost = (
                modified_data['Labor_Expense'].iloc[0] +
                modified_data['Utilities_Expense'].iloc[0] +
                modified_data['Maintenance_Expense'].iloc[0] +
                modified_data['Chemicals_Expense'].iloc[0] +
                modified_data['Admin_Expense'].iloc[0]
            )
            
            # Prepare results
            results = {
                'scenario': {
                    'base': base_scenario,
                    'changes': changes
                },
                'predictions': {
                    'net_profit': float(profit_pred[0]),
                    'project_duration': float(duration_pred[0]),
                    'total_cost': float(total_cost)
                },
                'changes_applied': list(changes.keys()),
                'timestamp': datetime.now().isoformat()
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error in what-if simulation: {str(e)}")
            raise
    
    def create_scenario_data(self, scenario):
        """Create a single row of data for scenario simulation"""
        
        # Start with a sample from the dataset
        sample_data = self.combined_data.iloc[0:1].copy()
        
        # Update with scenario parameters
        for key, value in scenario.items():
            if key in sample_data.columns:
                sample_data[key] = value
        
        return sample_data
    
    def recalculate_derived_features(self, data):
        """Recalculate derived features after scenario changes"""
        
        # Recalculate financial ratios
        data['Total_Expense'] = (
            data['Labor_Expense'] + data['Utilities_Expense'] + 
            data['Maintenance_Expense'] + data['Chemicals_Expense'] + 
            data['Admin_Expense']
        )
        
        data['Revenue'] = data['Quantity_KG'] * data['Sale_Price_per_KG']
        data['Direct_Cost'] = data['Quantity_KG'] * data['Cost_Price_per_KG']
        data['Gross_Profit'] = data['Revenue'] - data['Direct_Cost']
        data['Net_Profit'] = data['Gross_Profit'] - data['Total_Expense']
        
        # Recalculate ratios
        data['Profit_Margin'] = (data['Net_Profit'] / data['Revenue']) * 100
        data['Cost_Margin'] = (data['Total_Expense'] / data['Revenue']) * 100
        
        data['Price_Ratio'] = data['Sale_Price_per_KG'] / data['Cost_Price_per_KG']
        data['Chrome_Price_Ratio'] = data['Chrome_Ore_Price_ZAR_per_tonne'] / data['Sale_Price_per_KG']
        
        return data
    
    def predict_profit(self, X):
        """Predict Net Profit"""
        if self.profit_model is None:
            raise ValueError("Profit model not trained. Call train_profit_model() first.")
        
        X_scaled = self.profit_scaler.transform(X)
        return self.profit_model.predict(X_scaled)
    
    def predict_duration(self, X):
        """Predict Project Duration"""
        if self.duration_model is None:
            raise ValueError("Duration model not trained. Call train_duration_model() first.")
        
        X_scaled = self.duration_scaler.transform(X)
        return self.duration_model.predict(X_scaled)
    
    def save_models(self, filepath='models/'):
        """Save trained models and scalers"""
        
        import os
        os.makedirs(filepath, exist_ok=True)
        
        try:
            # Save profit model
            joblib.dump(self.profit_model, f'{filepath}/profit_model_fast.joblib')
            joblib.dump(self.profit_scaler, f'{filepath}/profit_scaler_fast.joblib')
            
            # Save duration model
            joblib.dump(self.duration_model, f'{filepath}/duration_model_fast.joblib')
            joblib.dump(self.duration_scaler, f'{filepath}/duration_scaler_fast.joblib')
            
            # Save feature names and metrics
            model_info = {
                'feature_names_profit': self.feature_names_profit,
                'feature_names_duration': self.feature_names_duration,
                'profit_metrics': self.profit_metrics,
                'duration_metrics': self.duration_metrics
            }
            
            with open(f'{filepath}/model_info_fast.json', 'w') as f:
                json.dump(model_info, f, indent=2)
            
            logger.info(f"Fast models saved to {filepath}")
            
        except Exception as e:
            logger.error(f"Error saving models: {str(e)}")
            raise
    
    def load_models(self, filepath='models/'):
        """Load trained models and scalers"""
        
        try:
            # Try to load fast models first
            try:
                self.profit_model = joblib.load(f'{filepath}/profit_model_fast.joblib')
                self.profit_scaler = joblib.load(f'{filepath}/profit_scaler_fast.joblib')
                self.duration_model = joblib.load(f'{filepath}/duration_model_fast.joblib')
                self.duration_scaler = joblib.load(f'{filepath}/duration_scaler_fast.joblib')
                
                # Load model info
                with open(f'{filepath}/model_info_fast.json', 'r') as f:
                    model_info = json.load(f)
                
                self.feature_names_profit = model_info['feature_names_profit']
                self.feature_names_duration = model_info['feature_names_duration']
                self.profit_metrics = model_info['profit_metrics']
                self.duration_metrics = model_info['duration_metrics']
                
                logger.info("Fast models loaded successfully")
                
            except FileNotFoundError:
                # Fall back to regular models
                self.profit_model = joblib.load(f'{filepath}/profit_model.joblib')
                self.profit_scaler = joblib.load(f'{filepath}/profit_scaler.joblib')
                self.duration_model = joblib.load(f'{filepath}/duration_model.joblib')
                self.duration_scaler = joblib.load(f'{filepath}/duration_scaler.joblib')
                
                # Load model info
                with open(f'{filepath}/model_info.json', 'r') as f:
                    model_info = json.load(f)
                
                self.feature_names_profit = model_info['feature_names_profit']
                self.feature_names_duration = model_info['feature_names_duration']
                self.profit_metrics = model_info['profit_metrics']
                self.duration_metrics = model_info['duration_metrics']
                
                logger.info("Regular models loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            raise
    
    def get_model_performance(self):
        """Get model performance metrics"""
        
        return {
            'profit_model': self.profit_metrics,
            'duration_model': self.duration_metrics
        }
    
    def get_feature_importance(self):
        """Get feature importance for both models"""
        
        if self.profit_model is None or self.duration_model is None:
            raise ValueError("Models not trained. Call train_models() first.")
        
        profit_importance = dict(zip(self.feature_names_profit, 
                                   self.profit_model.feature_importances_))
        duration_importance = dict(zip(self.feature_names_duration, 
                                     self.duration_model.feature_importances_))
        
        return {
            'profit_model': dict(sorted(profit_importance.items(), 
                                       key=lambda x: x[1], reverse=True)[:20]),
            'duration_model': dict(sorted(duration_importance.items(), 
                                         key=lambda x: x[1], reverse=True)[:20])
        }
    
    def generate_sample_scenarios(self):
        """Generate sample scenarios for demonstration"""
        
        # Get a sample from the dataset
        sample = self.combined_data.iloc[0].to_dict()
        
        # Create base scenario
        base_scenario = {
            'Sale_Price_per_KG': sample['Sale_Price_per_KG'],
            'Cost_Price_per_KG': sample['Cost_Price_per_KG'],
            'Quantity_KG': sample['Quantity_KG'],
            'Labor_Expense': sample['Labor_Expense'],
            'Utilities_Expense': sample['Utilities_Expense'],
            'Maintenance_Expense': sample['Maintenance_Expense'],
            'Chemicals_Expense': sample['Chemicals_Expense'],
            'Admin_Expense': sample['Admin_Expense'],
            'Chrome_Ore_Price_ZAR_per_tonne': sample['Chrome_Ore_Price_ZAR_per_tonne']
        }
        
        # Define sample changes
        scenarios = {
            'labor_increase_20': {'Labor_Expense': 0.2},
            'fuel_price_increase_15': {'Utilities_Expense': 0.15},
            'chrome_price_increase_25': {'Sale_Price_per_KG': 0.25},
            'quantity_increase_30': {'Quantity_KG': 0.3},
            'maintenance_increase_10': {'Maintenance_Expense': 0.1},
            'combined_scenario': {
                'Labor_Expense': 0.15,
                'Utilities_Expense': 0.1,
                'Sale_Price_per_KG': 0.2
            }
        }
        
        results = {}
        for scenario_name, changes in scenarios.items():
            try:
                result = self.simulate_what_if_change(base_scenario, changes)
                results[scenario_name] = result
            except Exception as e:
                logger.error(f"Error in scenario {scenario_name}: {str(e)}")
                results[scenario_name] = {'error': str(e)}
        
        return results


def main():
    """Main function to demonstrate the fast ML module"""
    
    # Initialize the fast ML module
    ml_module = MenilinksMLModuleFast()
    
    # Train models
    print("Training models (fast version)...")
    ml_module.train_models()
    
    # Save models
    print("Saving models...")
    ml_module.save_models()
    
    # Get model performance
    performance = ml_module.get_model_performance()
    print("\nModel Performance:")
    print(json.dumps(performance, indent=2))
    
    # Get feature importance
    importance = ml_module.get_feature_importance()
    print("\nTop 10 Feature Importance (Profit Model):")
    for feature, imp in list(importance['profit_model'].items())[:10]:
        print(f"{feature}: {imp:.4f}")
    
    # Generate sample scenarios
    print("\nGenerating sample scenarios...")
    scenarios = ml_module.generate_sample_scenarios()
    print(json.dumps(scenarios, indent=2))
    
    print("\nFast ML Module setup complete!")


if __name__ == "__main__":
    main()
