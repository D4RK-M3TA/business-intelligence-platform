import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys
import joblib

# Add the ML_projpredic directory to the path
ml_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
    'ML_projpredic'
)
sys.path.append(ml_path)

class ProjectPredictionService:
    """
    Service for predicting project cost and duration using the actual ML model
    """
    
    def __init__(self):
        # Use absolute paths to ensure we find the models
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        self.data_path = os.path.join(project_root, 'ML_projpredic', 'menilinks_project_data.csv')
        self.duration_model_path = os.path.join(project_root, 'ML_projpredic', 'duration_model.joblib')
        self.cost_model_path = os.path.join(project_root, 'ML_projpredic', 'cost_model.joblib')
        
        self.load_data()
        self.load_models()
    
    def load_data(self):
        """Load the historical project data"""
        try:
            self.df = pd.read_csv(self.data_path)
            # Convert date columns to datetime
            self.df['Start_Date'] = pd.to_datetime(self.df['Start_Date'])
            self.df['End_Date'] = pd.to_datetime(self.df['End_Date'])
            
            # Calculate additional features
            self.df['Month'] = self.df['Start_Date'].dt.month
            self.df['Year'] = self.df['Start_Date'].dt.year
            self.df['Day_of_Week'] = self.df['Start_Date'].dt.dayofweek
            self.df['Quarter'] = self.df['Start_Date'].dt.quarter
            
            print(f"Loaded {len(self.df)} historical projects")
        except Exception as e:
            print(f"Error loading data: {e}")
            # Create sample data if file doesn't exist
            self.create_sample_data()
    
    def load_models(self):
        """Load the trained ML models"""
        try:
            if os.path.exists(self.duration_model_path) and os.path.exists(self.cost_model_path):
                print(f"Loading ML models from: {self.duration_model_path}")
                self.duration_model = joblib.load(self.duration_model_path)
                self.cost_model = joblib.load(self.cost_model_path)
                print("ML models loaded successfully")
            else:
                print("ML models not found, will use fallback predictions")
                print(f"Duration model path: {self.duration_model_path} - exists: {os.path.exists(self.duration_model_path)}")
                print(f"Cost model path: {self.cost_model_path} - exists: {os.path.exists(self.cost_model_path)}")
                self.duration_model = None
                self.cost_model = None
        except Exception as e:
            print(f"Error loading ML models: {e}")
            self.duration_model = None
            self.cost_model = None
    
    def create_sample_data(self):
        """Create sample data if the CSV file doesn't exist"""
        sample_data = {
            'Project_ID': ['MLK-PJ-1001', 'MLK-PJ-1002', 'MLK-PJ-1003', 'MLK-PJ-1004', 'MLK-PJ-1005'],
            'Task_Type': ['Loading', 'Transport', 'Loading', 'Washing', 'Loading'],
            'Load_Count': [9, 7, 2, 18, 2],
            'Material_Status': ['Crushed', 'Crushed', 'Crushed', 'Uncrushed', 'Crushed'],
            'Start_Date': ['2023-04-17', '2024-07-04', '2022-03-17', '2022-01-10', '2022-02-21'],
            'End_Date': ['2023-05-01', '2024-07-16', '2022-03-22', '2022-01-12', '2022-03-02'],
            'Duration_Days': [14, 12, 5, 2, 9],
            'Cost_ZAR': [79376.15, 104314.49, 37380.17, 32464.99, 99890.91]
        }
        self.df = pd.DataFrame(sample_data)
        self.df['Start_Date'] = pd.to_datetime(self.df['Start_Date'])
        self.df['End_Date'] = pd.to_datetime(self.df['End_Date'])
        self.df['Month'] = self.df['Start_Date'].dt.month
        self.df['Year'] = self.df['Start_Date'].dt.year
        self.df['Day_of_Week'] = self.df['Start_Date'].dt.dayofweek
        self.df['Quarter'] = self.df['Start_Date'].dt.quarter
    
    def predict_project(self, task_type, load_count, material_status, start_date):
        """
        Predict both duration and cost for a project using the actual ML model
        """
        # Validate and constrain input parameters
        load_count = max(1, min(load_count, 1000))  # Constrain to reasonable range
        
        # Use the new optimized ML models
        use_ml_models = True
        
        if use_ml_models and self.duration_model is not None and self.cost_model is not None:
            try:
                result = self._predict_with_regular_ml_models(task_type, load_count, material_status, start_date)
                
                # Apply realistic constraints to the results
                duration, cost = result
                
                # Ensure minimum realistic duration based on load count
                min_duration = max(1, load_count / 50)  # At least 1 day, roughly 50 loads per day
                duration = max(duration, min_duration)
                
                # Ensure minimum realistic cost based on load count and task type
                base_cost_per_load = {
                    'Loading': 2000,
                    'Transport': 3000,
                    'Washing': 1500,
                    'Weighing': 1000,
                    'Crushing': 2500,
                    'Quality Testing': 1800
                }.get(task_type, 2000)
                
                min_cost = load_count * base_cost_per_load
                cost = max(cost, min_cost)
                
                # Cap extremely high values
                duration = min(duration, 365)  # Max 1 year
                cost = min(cost, 10000000)  # Max 10 million Rands
                
                return duration, cost
                
            except Exception as e:
                print(f"Error using regular ML models: {e}")
                return self._predict_fallback(task_type, load_count, material_status, start_date)
        else:
            return self._predict_fallback(task_type, load_count, material_status, start_date)
    
    def _predict_with_regular_ml_models(self, task_type, load_count, material_status, start_date):
        """
        Use the regular ML models for predictions with proper feature engineering
        """
        try:
            # Create a DataFrame with the input features
            import pandas as pd
            import numpy as np
            
            # Parse start date
            if isinstance(start_date, str):
                start_date = pd.to_datetime(start_date)
            
            # Calculate basic features
            cost_per_load = 5000  # Default cost per load
            load_density = load_count / max(1, 25)  # Assume 25 loads per day capacity
            cost_per_day = cost_per_load * min(load_count, 25)  # Cost for one day's capacity
            
            # Create base features
            features = {
                'Load_Count': load_count,
                'Cost_per_Load': cost_per_load,
                'Load_Density': load_density,
                'Cost_per_Day': cost_per_day,
                'Material_Status_Code': 1 if material_status == 'Crushed' else 2 if material_status == 'Uncrushed' else 3
            }
            
            # Create interaction features based on model_info.json
            task_material_combinations = [
                f'Load_Type_Interaction_Task_Type_{task_type}_Material_Status_{material_status}'
            ]
            
            # Initialize all interaction features to 0
            interaction_features = {
                'Load_Type_Interaction_Task_Type_Loading_Material_Status_Tailings': 0,
                'Load_Type_Interaction_Task_Type_Loading_Material_Status_Uncrushed': 0,
                'Load_Type_Interaction_Task_Type_Quality Testing_Material_Status_Tailings': 0,
                'Load_Type_Interaction_Task_Type_Quality Testing_Material_Status_Uncrushed': 0,
                'Load_Type_Interaction_Task_Type_Transport_Material_Status_Tailings': 0,
                'Load_Type_Interaction_Task_Type_Transport_Material_Status_Uncrushed': 0,
                'Load_Type_Interaction_Task_Type_Washing_Material_Status_Tailings': 0,
                'Load_Type_Interaction_Task_Type_Washing_Material_Status_Uncrushed': 0,
                'Load_Type_Interaction_Task_Type_Weighing_Material_Status_Tailings': 0,
                'Load_Type_Interaction_Task_Type_Weighing_Material_Status_Uncrushed': 0,
            }
            
            # Set the appropriate interaction feature to 1
            interaction_key = f'Load_Type_Interaction_Task_Type_{task_type}_Material_Status_{material_status}'
            if interaction_key in interaction_features:
                interaction_features[interaction_key] = 1
            
            # Combine all features
            all_features = {**features, **interaction_features}
            
            # Create DataFrame with features in the correct order
            feature_names = [
                'Load_Count', 'Cost_per_Load', 'Load_Density', 'Cost_per_Day',
                'Load_Type_Interaction_Task_Type_Loading_Material_Status_Tailings',
                'Load_Type_Interaction_Task_Type_Loading_Material_Status_Uncrushed',
                'Load_Type_Interaction_Task_Type_Quality Testing_Material_Status_Tailings',
                'Load_Type_Interaction_Task_Type_Quality Testing_Material_Status_Uncrushed',
                'Load_Type_Interaction_Task_Type_Transport_Material_Status_Tailings',
                'Load_Type_Interaction_Task_Type_Transport_Material_Status_Uncrushed',
                'Load_Type_Interaction_Task_Type_Washing_Material_Status_Tailings',
                'Load_Type_Interaction_Task_Type_Washing_Material_Status_Uncrushed',
                'Load_Type_Interaction_Task_Type_Weighing_Material_Status_Tailings',
                'Load_Type_Interaction_Task_Type_Weighing_Material_Status_Uncrushed',
                'Material_Status_Code'
            ]
            
            # Create feature array in correct order
            feature_array = np.array([[all_features[name] for name in feature_names]])
            
            # Load scalers
            duration_scaler_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ML_projpredic', 'duration_scaler.joblib')
            cost_scaler_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ML_projpredic', 'cost_scaler.joblib')
            
            if os.path.exists(duration_scaler_path) and os.path.exists(cost_scaler_path):
                duration_scaler = joblib.load(duration_scaler_path)
                cost_scaler = joblib.load(cost_scaler_path)
                
                # Scale features
                scaled_features = duration_scaler.transform(feature_array)
                
                # Make predictions
                duration = self.duration_model.predict(scaled_features)[0]
                cost = self.cost_model.predict(scaled_features)[0]
                
                return float(duration), float(cost)
            else:
                raise Exception("Scalers not found")
                
        except Exception as e:
            print(f"Error in regular ML model prediction: {e}")
            raise e
    
    def _predict_with_ml_model(self, task_type, load_count, material_status, start_date):
        """
        Use the new optimized ML model for predictions
        """
        try:
            # Import the optimized prediction function
            import sys
            import os
            ml_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'ML_projpredic')
            if ml_path not in sys.path:
                sys.path.append(ml_path)
            
            from project_prediction import predict_project_optimized
            
            # Use the optimized prediction function
            duration, cost = predict_project_optimized(task_type, load_count, material_status, start_date)
            
            # Apply realistic constraints based on actual data patterns
            # Get historical data for this task type
            similar_projects = self.df[self.df['Task_Type'] == task_type]
            if len(similar_projects) > 0:
                avg_duration = similar_projects['Duration_Days'].mean()
                # Use Actual_Cost_ZAR if available, otherwise fall back to Estimated_Cost_ZAR
                cost_column = 'Actual_Cost_ZAR' if 'Actual_Cost_ZAR' in similar_projects.columns else 'Estimated_Cost_ZAR'
                if cost_column not in similar_projects.columns:
                    cost_column = 'Cost_ZAR'  # Fallback to original column name
                avg_cost_per_load = float(similar_projects[cost_column].sum()) / float(similar_projects['Load_Count'].sum())
                
                # Ensure duration is realistic based on actual data patterns
                min_duration = max(1, avg_duration * 0.4)  # Allow shorter projects
                max_duration = avg_duration * 1.8  # Allow longer projects
                duration = max(min_duration, min(duration, max_duration))
                
                # Ensure cost per load is realistic (within 40% of historical average)
                min_cost_per_load = avg_cost_per_load * 0.6
                max_cost_per_load = avg_cost_per_load * 1.4
                predicted_cost_per_load = cost / max(load_count, 1)
                
                if predicted_cost_per_load < min_cost_per_load:
                    cost = min_cost_per_load * load_count
                elif predicted_cost_per_load > max_cost_per_load:
                    cost = max_cost_per_load * load_count
            
            # Apply material status adjustments based on actual data
            material_multipliers = {
                'Crushed': 1.0,
                'Uncrushed': 1.1,
                'Tailings': 1.2
            }
            cost *= float(material_multipliers.get(material_status, 1.0))

            # Deterministic duration baseline based on task-specific throughput (loads per day)
            # Use fractional days with a 0.5-day floor to allow same-day predictions
            import math
            task_throughput_loads_per_day = {
                'Loading': 25,
                'Transport': 20,
                'Washing': 30,
                'Weighing': 40,
                'Crushing': 25,
                'Quality Testing': 35
            }
            throughput = task_throughput_loads_per_day.get(task_type, 25)
            baseline_duration = (float(load_count) / max(1, throughput)) * float(material_multipliers.get(material_status, 1.0))
            # Round to one decimal for stability and floor at 0.5 day
            baseline_duration = max(0.5, round(baseline_duration, 1))
            duration = max(duration, baseline_duration)
            
            min_cost_per_load = {
                'Loading': 4000,
                'Transport': 5000,
                'Washing': 3000,
                'Crushing': 4000,
                'Weighing': 3000,
                'Quality Testing': 4000
            }.get(task_type, 4000)
            
            min_cost = load_count * min_cost_per_load
            cost = max(cost, min_cost)
            
            return max(1, duration), max(10000, cost)
            
        except Exception as e:
            print(f"Error using optimized ML model: {e}")
            return self._predict_fallback(task_type, load_count, material_status, start_date)
    
    def _predict_fallback(self, task_type, load_count, material_status, start_date):
        """
        Fallback prediction method using historical data patterns
        """
        try:
            # Filter data by similar projects
            similar_projects = self.df[
                (self.df['Task_Type'] == task_type) &
                (self.df['Material_Status'] == material_status)
            ]
            
            if len(similar_projects) == 0:
                # If no similar projects, use all data for this task type
                similar_projects = self.df[self.df['Task_Type'] == task_type]
            
            if len(similar_projects) == 0:
                # If still no data, use all data
                similar_projects = self.df
            
            # Deterministic duration based on task-specific throughput and material status
            import math
            material_multipliers = {
                'Crushed': 1.0,
                'Uncrushed': 1.1,
                'Tailings': 1.2
            }
            task_throughput_loads_per_day = {
                'Loading': 25,
                'Transport': 20,
                'Washing': 30,
                'Weighing': 40,
                'Crushing': 25,
                'Quality Testing': 35
            }
            throughput = task_throughput_loads_per_day.get(task_type, 25)
            base_days = math.ceil(float(load_count) / max(1, throughput))
            duration = base_days * float(material_multipliers.get(material_status, 1.0))
            duration = min(max(1, duration), 365)
            
            # Calculate cost based on actual historical cost per load
            # Use Actual_Cost_ZAR if available, otherwise fall back to Estimated_Cost_ZAR
            cost_column = 'Actual_Cost_ZAR' if 'Actual_Cost_ZAR' in similar_projects.columns else 'Estimated_Cost_ZAR'
            if cost_column not in similar_projects.columns:
                cost_column = 'Cost_ZAR'  # Fallback to original column name
            
            total_cost = float(similar_projects[cost_column].sum())
            total_loads = float(similar_projects['Load_Count'].sum())
            cost_per_load = total_cost / total_loads if total_loads > 0 else 5000
            
            # Base cost calculation using actual cost per load
            base_cost = cost_per_load * load_count
            
            # Apply material status multiplier based on actual data patterns
            # Looking at the data, material status has moderate impact
            material_multipliers = {
                'Crushed': 1.0,
                'Uncrushed': 1.1,  # Slightly higher cost for uncrushed
                'Tailings': 1.2    # Higher cost for tailings processing
            }
            cost = base_cost * float(material_multipliers.get(material_status, 1.0))
            
            # Add duration factor (longer projects may have additional costs)
            # But keep this minimal to avoid over-inflation
            duration_factor = 1 + (float(duration) / 30) * 0.1  # 10% increase for very long projects
            cost *= duration_factor
            
            # Remove random variation to keep deterministic
            
            # Ensure minimum realistic cost based on actual data
            min_cost_per_load = {
                'Loading': 4000,
                'Transport': 5000,
                'Washing': 3000,
                'Crushing': 4000,
                'Weighing': 3000,
                'Quality Testing': 4000
            }.get(task_type, 4000)
            
            min_cost = load_count * min_cost_per_load
            cost = max(cost, min_cost)
            
            # Cap extremely high values
            duration = min(duration, 365)  # Max 1 year
            cost = min(cost, 10000000)  # Max 10 million Rands
            
            return max(1, round(duration, 1)), max(10000, round(cost, 2))
            
        except Exception as e:
            print(f"Error in fallback prediction: {e}")
            # Return realistic default values based on actual data patterns
            default_durations = {
                'Loading': 8,
                'Transport': 10,
                'Washing': 6,
                'Crushing': 8,
                'Weighing': 7,
                'Quality Testing': 8
            }
            default_costs_per_load = {
                'Loading': 6000,
                'Transport': 8000,
                'Washing': 4000,
                'Crushing': 7000,
                'Weighing': 5000,
                'Quality Testing': 8000
            }
            
            duration = default_durations.get(task_type, 8)
            cost_per_load = default_costs_per_load.get(task_type, 6000)
            cost = load_count * cost_per_load
            
            return duration, round(cost, 2)
    
    def get_historical_stats(self, task_type=None, material_status=None):
        """
        Get historical statistics for analysis
        """
        filtered_df = self.df.copy()
        
        if task_type:
            filtered_df = filtered_df[filtered_df['Task_Type'] == task_type]
        
        if material_status:
            filtered_df = filtered_df[filtered_df['Material_Status'] == material_status]
        
        if len(filtered_df) == 0:
            return None
        
        # Use Actual_Cost_ZAR if available, otherwise fall back to Estimated_Cost_ZAR
        cost_column = 'Actual_Cost_ZAR' if 'Actual_Cost_ZAR' in filtered_df.columns else 'Estimated_Cost_ZAR'
        if cost_column not in filtered_df.columns:
            cost_column = 'Cost_ZAR'  # Fallback to original column name
        
        stats = {
            'total_projects': len(filtered_df),
            'avg_duration': filtered_df['Duration_Days'].mean(),
            'avg_cost': filtered_df[cost_column].mean(),
            'avg_load_count': filtered_df['Load_Count'].mean(),
            'min_duration': filtered_df['Duration_Days'].min(),
            'max_duration': filtered_df['Duration_Days'].max(),
            'min_cost': filtered_df[cost_column].min(),
            'max_cost': filtered_df[cost_column].max(),
        }
        
        return stats

# Global instance
prediction_service = ProjectPredictionService() 