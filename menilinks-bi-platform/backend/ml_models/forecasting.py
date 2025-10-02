"""
Enhanced Sales Forecasting Model
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import joblib
import os
from datetime import datetime, timedelta
from django.conf import settings

class SalesForecastingModel:
    """Enhanced sales forecasting model"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.target_columns = ['revenue', 'net_profit']
        
    def prepare_features(self, df):
        """Prepare features for forecasting"""
        # Convert date to datetime
        df['sale_date'] = pd.to_datetime(df['sale_date'])
        
        # Extract time-based features
        df['year'] = df['sale_date'].dt.year
        df['month'] = df['sale_date'].dt.month
        df['quarter'] = df['sale_date'].dt.quarter
        df['day_of_week'] = df['sale_date'].dt.dayofweek
        df['day_of_year'] = df['sale_date'].dt.dayofyear
        
        # Create lag features
        df = df.sort_values('sale_date')
        df['revenue_lag1'] = df['revenue'].shift(1)
        df['revenue_lag7'] = df['revenue'].shift(7)
        df['revenue_lag30'] = df['revenue'].shift(30)
        
        df['profit_lag1'] = df['net_profit'].shift(1)
        df['profit_lag7'] = df['net_profit'].shift(7)
        df['profit_lag30'] = df['net_profit'].shift(30)
        
        # Rolling statistics
        df['revenue_ma7'] = df['revenue'].rolling(window=7).mean()
        df['revenue_ma30'] = df['revenue'].rolling(window=30).mean()
        df['profit_ma7'] = df['net_profit'].rolling(window=7).mean()
        df['profit_ma30'] = df['net_profit'].rolling(window=30).mean()
        
        # Price and quantity features
        df['avg_price_per_kg'] = df['revenue'] / df['quantity_kg']
        df['price_quantity_ratio'] = df['sale_price_per_kg'] / df['cost_price_per_kg']
        
        # Customer features
        customer_revenue = df.groupby('customer')['revenue'].transform('mean')
        df['customer_avg_revenue'] = customer_revenue
        
        # Material status encoding
        material_encoding = {'Crushed': 1, 'Uncrushed': 2, 'Tailings': 3}
        df['material_status_code'] = df['material_status'].map(material_encoding)
        
        # Seasonal features
        df['is_quarter_end'] = df['month'].isin([3, 6, 9, 12]).astype(int)
        df['is_year_end'] = df['month'].isin([11, 12]).astype(int)
        
        # Trend features
        df['days_since_start'] = (df['sale_date'] - df['sale_date'].min()).dt.days
        
        # Remove rows with NaN values
        df = df.dropna()
        
        return df
    
    def train(self, sales_data):
        """Train the forecasting model"""
        try:
            # Prepare features
            df = self.prepare_features(sales_data)
            
            # Define feature columns
            self.feature_columns = [
                'year', 'month', 'quarter', 'day_of_week', 'day_of_year',
                'revenue_lag1', 'revenue_lag7', 'revenue_lag30',
                'profit_lag1', 'profit_lag7', 'profit_lag30',
                'revenue_ma7', 'revenue_ma30', 'profit_ma7', 'profit_ma30',
                'avg_price_per_kg', 'price_quantity_ratio',
                'customer_avg_revenue', 'material_status_code',
                'is_quarter_end', 'is_year_end', 'days_since_start',
                'quantity_kg', 'sale_price_per_kg', 'cost_price_per_kg'
            ]
            
            # Prepare X and y
            X = df[self.feature_columns]
            y_revenue = df['revenue']
            y_profit = df['net_profit']
            
            # Split data
            X_train, X_test, y_revenue_train, y_revenue_test, y_profit_train, y_profit_test = train_test_split(
                X, y_revenue, y_profit, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train revenue model
            revenue_model = RandomForestRegressor(
                n_estimators=200,
                max_depth=20,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42
            )
            revenue_model.fit(X_train_scaled, y_revenue_train)
            
            # Train profit model
            profit_model = RandomForestRegressor(
                n_estimators=200,
                max_depth=20,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42
            )
            profit_model.fit(X_train_scaled, y_profit_train)
            
            # Evaluate models
            revenue_pred = revenue_model.predict(X_test_scaled)
            profit_pred = profit_model.predict(X_test_scaled)
            
            revenue_mse = mean_squared_error(y_revenue_test, revenue_pred)
            revenue_r2 = r2_score(y_revenue_test, revenue_pred)
            revenue_mae = mean_absolute_error(y_revenue_test, revenue_pred)
            
            profit_mse = mean_squared_error(y_profit_test, profit_pred)
            profit_r2 = r2_score(y_profit_test, profit_pred)
            profit_mae = mean_absolute_error(y_profit_test, profit_pred)
            
            # Store models
            self.model = {
                'revenue_model': revenue_model,
                'profit_model': profit_model,
                'scaler': self.scaler,
                'feature_columns': self.feature_columns,
                'performance_metrics': {
                    'revenue': {'mse': revenue_mse, 'r2': revenue_r2, 'mae': revenue_mae},
                    'profit': {'mse': profit_mse, 'r2': profit_r2, 'mae': profit_mae}
                }
            }
            
            return {
                'success': True,
                'performance_metrics': self.model['performance_metrics']
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def forecast(self, periods=12, last_date=None):
        """Generate sales forecast"""
        try:
            if self.model is None:
                return None, "Model not trained"
            
            if last_date is None:
                last_date = datetime.now().date()
            
            # Generate future dates
            future_dates = pd.date_range(
                start=last_date + timedelta(days=1),
                periods=periods,
                freq='D'
            )
            
            # Create future data frame
            future_df = pd.DataFrame({'sale_date': future_dates})
            
            # Add basic features
            future_df['year'] = future_df['sale_date'].dt.year
            future_df['month'] = future_df['sale_date'].dt.month
            future_df['quarter'] = future_df['sale_date'].dt.quarter
            future_df['day_of_week'] = future_df['sale_date'].dt.dayofweek
            future_df['day_of_year'] = future_df['sale_date'].dt.dayofyear
            future_df['is_quarter_end'] = future_df['month'].isin([3, 6, 9, 12]).astype(int)
            future_df['is_year_end'] = future_df['month'].isin([11, 12]).astype(int)
            
            # Add dummy values for other features (will be improved with actual data)
            for col in self.feature_columns:
                if col not in future_df.columns:
                    if 'lag' in col or 'ma' in col:
                        future_df[col] = 0  # Will be updated with actual values
                    elif col in ['quantity_kg', 'sale_price_per_kg', 'cost_price_per_kg']:
                        future_df[col] = 1000  # Default values
                    elif col == 'material_status_code':
                        future_df[col] = 1  # Default to Crushed
                    elif col == 'customer_avg_revenue':
                        future_df[col] = 5000000  # Default average
                    elif col == 'avg_price_per_kg':
                        future_df[col] = 2500  # Default average price
                    elif col == 'price_quantity_ratio':
                        future_df[col] = 1.5  # Default ratio
                    elif col == 'days_since_start':
                        future_df[col] = 1000  # Default days
                    else:
                        future_df[col] = 0
            
            # Prepare features
            X_future = future_df[self.feature_columns]
            X_future_scaled = self.scaler.transform(X_future)
            
            # Make predictions
            revenue_forecast = self.model['revenue_model'].predict(X_future_scaled)
            profit_forecast = self.model['profit_model'].predict(X_future_scaled)
            
            # Create forecast results
            forecast_results = []
            for i, date in enumerate(future_dates):
                forecast_results.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'revenue_forecast': max(0, revenue_forecast[i]),
                    'profit_forecast': max(0, profit_forecast[i]),
                    'confidence': max(0.5, 0.9 - (i * 0.02))  # Decreasing confidence over time
                })
            
            return forecast_results, None
            
        except Exception as e:
            return None, str(e)
    
    def save_model(self, filepath):
        """Save the trained model"""
        try:
            if self.model is None:
                return False, "No model to save"
            
            joblib.dump(self.model, filepath)
            return True, "Model saved successfully"
            
        except Exception as e:
            return False, str(e)
    
    def load_model(self, filepath):
        """Load a trained model"""
        try:
            if os.path.exists(filepath):
                self.model = joblib.load(filepath)
                self.scaler = self.model['scaler']
                self.feature_columns = self.model['feature_columns']
                return True, "Model loaded successfully"
            else:
                return False, "Model file not found"
                
        except Exception as e:
            return False, str(e)


class CustomerSegmentationModel:
    """Customer segmentation model"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        
    def prepare_customer_features(self, sales_data):
        """Prepare customer features for segmentation"""
        # Group by customer
        customer_features = sales_data.groupby('customer').agg({
            'revenue': ['sum', 'mean', 'count'],
            'net_profit': ['sum', 'mean'],
            'quantity_kg': ['sum', 'mean'],
            'sale_price_per_kg': 'mean',
            'sale_date': ['min', 'max']
        }).reset_index()
        
        # Flatten column names
        customer_features.columns = [
            'customer', 'total_revenue', 'avg_revenue', 'purchase_count',
            'total_profit', 'avg_profit', 'total_quantity', 'avg_quantity',
            'avg_price', 'first_purchase', 'last_purchase'
        ]
        
        # Calculate additional features
        customer_features['profit_margin'] = customer_features['total_profit'] / customer_features['total_revenue']
        customer_features['avg_order_value'] = customer_features['total_revenue'] / customer_features['purchase_count']
        customer_features['customer_lifetime_days'] = (
            pd.to_datetime(customer_features['last_purchase']) - 
            pd.to_datetime(customer_features['first_purchase'])
        ).dt.days
        
        # Remove infinite values
        customer_features = customer_features.replace([np.inf, -np.inf], np.nan)
        customer_features = customer_features.dropna()
        
        return customer_features
    
    def segment_customers(self, sales_data, n_clusters=4):
        """Segment customers into groups"""
        try:
            from sklearn.cluster import KMeans
            
            # Prepare features
            customer_features = self.prepare_customer_features(sales_data)
            
            # Select features for clustering
            feature_cols = [
                'total_revenue', 'avg_revenue', 'purchase_count',
                'total_profit', 'avg_profit', 'profit_margin',
                'avg_order_value', 'customer_lifetime_days'
            ]
            
            X = customer_features[feature_cols]
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Perform clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            clusters = kmeans.fit_predict(X_scaled)
            
            # Add cluster labels
            customer_features['cluster'] = clusters
            
            # Analyze clusters
            cluster_analysis = customer_features.groupby('cluster').agg({
                'total_revenue': 'mean',
                'avg_revenue': 'mean',
                'purchase_count': 'mean',
                'total_profit': 'mean',
                'profit_margin': 'mean',
                'avg_order_value': 'mean',
                'customer_lifetime_days': 'mean'
            }).round(2)
            
            # Assign cluster names
            cluster_names = {
                0: 'High-Value Customers',
                1: 'Medium-Value Customers', 
                2: 'Low-Value Customers',
                3: 'New Customers'
            }
            
            customer_features['cluster_name'] = customer_features['cluster'].map(cluster_names)
            
            return {
                'customer_segments': customer_features.to_dict('records'),
                'cluster_analysis': cluster_analysis.to_dict(),
                'cluster_names': cluster_names
            }
            
        except Exception as e:
            return None, str(e) 