import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import time

def train_models_optimized():
    """
    Optimized version of model training with faster hyperparameter tuning
    """
    print("Loading data...")
    # Load the data
    df = pd.read_csv('menilinks_project_data.csv')
    print(f"Dataset size: {len(df)} records")

    # Convert date columns to datetime
    df['Start_Date'] = pd.to_datetime(df['Start_Date'])
    df['End_Date'] = pd.to_datetime(df['End_Date'])

    # Feature engineering
    print("Engineering features...")
    df['Month'] = df['Start_Date'].dt.month
    df['Year'] = df['Start_Date'].dt.year
    df['Day_of_Week'] = df['Start_Date'].dt.dayofweek
    df['Quarter'] = df['Start_Date'].dt.quarter
    df['Load_Density'] = df['Load_Count'] / df['Duration_Days']
    df['Cost_per_Load'] = df['Cost_ZAR'] / df['Load_Count']
    df['Cost_per_Day'] = df['Cost_ZAR'] / df['Duration_Days']

    # Create interaction features
    df['Load_Type_Interaction'] = df['Load_Count'] * (df['Task_Type'].map({
        'Loading': 1,
        'Transport': 2,
        'Washing': 3,
        'Crushing': 4,
        'Weighing': 5,
        'Quality Testing': 6
    }))

    # Create material status encoding
    df['Material_Status_Code'] = df['Material_Status'].map({
        'Crushed': 1,
        'Uncrushed': 2,
        'Tailings': 3
    })

    # Prepare features and targets
    categorical_features = ['Task_Type', 'Material_Status']
    numerical_features = [
        'Load_Count', 'Month', 'Year', 'Day_of_Week', 'Quarter',
        'Load_Density', 'Cost_per_Load', 'Cost_per_Day',
        'Load_Type_Interaction', 'Material_Status_Code'
    ]

    X = df[categorical_features + numerical_features]
    y_duration = df['Duration_Days']
    y_cost = df['Cost_ZAR']

    # Create preprocessing pipeline
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features),
            ('num', StandardScaler(), numerical_features)
        ])

    # Split the data
    print("Splitting data...")
    X_train, X_test, y_duration_train, y_duration_test, y_cost_train, y_cost_test = train_test_split(
        X, y_duration, y_cost, test_size=0.2, random_state=42
    )

    # Use optimized RandomForest parameters (no GridSearchCV for speed)
    print("Training duration prediction model...")
    start_time = time.time()
    
    duration_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(
            n_estimators=200,  # Reduced from 300
            max_depth=20,      # Fixed depth
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1  # Use all CPU cores
        ))
    ])
    
    duration_pipeline.fit(X_train, y_duration_train)
    duration_time = time.time() - start_time
    print(f"Duration model trained in {duration_time:.2f} seconds")

    print("Training cost prediction model...")
    start_time = time.time()
    
    cost_pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(
            n_estimators=200,  # Reduced from 300
            max_depth=20,      # Fixed depth
            min_samples_split=5,
            min_samples_leaf=2,
            max_features='sqrt',
            random_state=42,
            n_jobs=-1  # Use all CPU cores
        ))
    ])
    
    cost_pipeline.fit(X_train, y_cost_train)
    cost_time = time.time() - start_time
    print(f"Cost model trained in {cost_time:.2f} seconds")

    # Make predictions
    print("Making predictions...")
    duration_predictions = duration_pipeline.predict(X_test)
    cost_predictions = cost_pipeline.predict(X_test)

    # Evaluate models
    print("\n" + "="*50)
    print("MODEL PERFORMANCE RESULTS")
    print("="*50)
    
    duration_mse = mean_squared_error(y_duration_test, duration_predictions)
    duration_r2 = r2_score(y_duration_test, duration_predictions)
    
    cost_mse = mean_squared_error(y_cost_test, cost_predictions)
    cost_r2 = r2_score(y_cost_test, cost_predictions)
    
    print(f"\nDuration Prediction Metrics:")
    print(f"  Mean Squared Error: {duration_mse:.2f}")
    print(f"  R² Score: {duration_r2:.4f}")
    print(f"  RMSE: {np.sqrt(duration_mse):.2f} days")
    
    print(f"\nCost Prediction Metrics:")
    print(f"  Mean Squared Error: {cost_mse:.2f}")
    print(f"  R² Score: {cost_r2:.4f}")
    print(f"  RMSE: R{np.sqrt(cost_mse):.2f}")

    # Save the models
    print("\nSaving models...")
    joblib.dump(duration_pipeline, 'duration_model.joblib')
    joblib.dump(cost_pipeline, 'cost_model.joblib')
    
    # Save label encoders for future use
    encoders = {
        'task_type_mapping': {
            'Loading': 1, 'Transport': 2, 'Washing': 3,
            'Crushing': 4, 'Weighing': 5, 'Quality Testing': 6
        },
        'material_status_mapping': {
            'Crushed': 1, 'Uncrushed': 2, 'Tailings': 3
        }
    }
    joblib.dump(encoders, 'label_encoders.joblib')
    
    print("Models saved successfully!")
    
    return {
        'duration_model': duration_pipeline,
        'cost_model': cost_pipeline,
        'duration_metrics': {'mse': duration_mse, 'r2': duration_r2, 'rmse': np.sqrt(duration_mse)},
        'cost_metrics': {'mse': cost_mse, 'r2': cost_r2, 'rmse': np.sqrt(cost_mse)},
        'training_time': duration_time + cost_time
    }

def predict_project_optimized(task_type, load_count, material_status, start_date):
    """
    Optimized prediction function
    """
    import os
    
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Load the models using absolute paths
    duration_model = joblib.load(os.path.join(script_dir, 'duration_model.joblib'))
    cost_model = joblib.load(os.path.join(script_dir, 'cost_model.joblib'))
    encoders = joblib.load(os.path.join(script_dir, 'label_encoders.joblib'))
    
    # Convert start_date to datetime if it's a string
    if isinstance(start_date, str):
        start_date = pd.to_datetime(start_date)
    
    # Create input DataFrame
    input_data = pd.DataFrame({
        'Task_Type': [task_type],
        'Material_Status': [material_status],
        'Load_Count': [load_count],
        'Month': [start_date.month],
        'Year': [start_date.year],
        'Day_of_Week': [start_date.weekday()],
        'Quarter': [(start_date.month - 1) // 3 + 1],
        'Load_Density': [load_count / 7],  # Initial estimate
        'Cost_per_Load': [0],  # Will be updated
        'Cost_per_Day': [0],  # Will be updated
        'Load_Type_Interaction': [load_count * encoders['task_type_mapping'][task_type]],
        'Material_Status_Code': [encoders['material_status_mapping'][material_status]]
    })
    
    # Make predictions
    duration = duration_model.predict(input_data)[0]
    
    # Update features based on duration prediction
    input_data['Load_Density'] = load_count / duration
    
    # Make cost prediction
    cost = cost_model.predict(input_data)[0]
    
    # Update cost-related features
    input_data['Cost_per_Load'] = cost / load_count
    input_data['Cost_per_Day'] = cost / duration
    
    # Make final predictions with updated features
    duration = duration_model.predict(input_data)[0]
    cost = cost_model.predict(input_data)[0]
    
    return duration, cost

def compare_with_original():
    """
    Compare performance with original smaller dataset
    """
    print("\n" + "="*50)
    print("COMPARISON WITH ORIGINAL DATASET")
    print("="*50)
    
    # Load original dataset
    df_original = pd.read_csv('menilinks_project_data_backup.csv')
    print(f"Original dataset size: {len(df_original)} records")
    
    # Load current dataset
    df_current = pd.read_csv('menilinks_project_data.csv')
    print(f"Expanded dataset size: {len(df_current)} records")
    print(f"Improvement factor: {len(df_current) / len(df_original):.1f}x more data")
    
    # Show data quality improvements
    print(f"\nData Quality Improvements:")
    print(f"  Date range: {df_current['Start_Date'].min()} to {df_current['Start_Date'].max()}")
    print(f"  Task types: {df_current['Task_Type'].nunique()} types")
    print(f"  Material statuses: {df_current['Material_Status'].nunique()} types")
    print(f"  Load count range: {df_current['Load_Count'].min()} to {df_current['Load_Count'].max()}")
    print(f"  Cost range: R{df_current['Cost_ZAR'].min():.2f} to R{df_current['Cost_ZAR'].max():.2f}")

# Backward compatibility function
def predict_project(task_type, load_count, material_status, start_date):
    """
    Backward compatibility function that calls the optimized version
    """
    return predict_project_optimized(task_type, load_count, material_status, start_date)

if __name__ == "__main__":
    print("Starting optimized model training...")
    results = train_models_optimized()
    
    # Test prediction
    print("\n" + "="*50)
    print("TESTING PREDICTION FUNCTION")
    print("="*50)
    
    task_type = "Loading"
    load_count = 15
    material_status = "Crushed"
    start_date = pd.to_datetime("2025-03-15")
    
    duration, cost = predict_project_optimized(task_type, load_count, material_status, start_date)
    print(f"\nExample Prediction:")
    print(f"  Task Type: {task_type}")
    print(f"  Load Count: {load_count}")
    print(f"  Material Status: {material_status}")
    print(f"  Start Date: {start_date.strftime('%Y-%m-%d')}")
    print(f"  Predicted Duration: {duration:.2f} days")
    print(f"  Predicted Cost: R{cost:.2f}")
    
    # Show comparison
    compare_with_original()
    
    print(f"\nTotal training time: {results['training_time']:.2f} seconds")
    print("Model training completed successfully!") 