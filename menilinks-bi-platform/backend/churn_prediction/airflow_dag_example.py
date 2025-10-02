"""
Airflow DAG for Customer Churn Prediction Model Training
Automated pipeline for weekly model retraining and deployment
"""

from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
from airflow.operators.email_operator import EmailOperator
from airflow.models import Variable
from datetime import datetime, timedelta
import os

# Default arguments
default_args = {
    'owner': 'data-science',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email': ['data-science@menilinks.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# DAG definition
dag = DAG(
    'churn_model_training_pipeline',
    default_args=default_args,
    description='Weekly customer churn model training and deployment',
    schedule_interval='0 2 * * 0',  # Every Sunday at 2 AM
    catchup=False,
    max_active_runs=1,
    tags=['ml', 'churn', 'production']
)

# Task functions
def validate_data():
    """Validate input data quality"""
    import pandas as pd
    from datetime import datetime
    
    data_path = Variable.get("churn_data_path", default_var="menilinks_combined_profit_expense_data.csv")
    
    # Load data
    df = pd.read_csv(data_path)
    
    # Basic validation
    assert len(df) > 0, "Data file is empty"
    assert 'Customer' in df.columns, "Customer column missing"
    assert 'Sale_Date' in df.columns, "Sale_Date column missing"
    assert 'Quantity_KG' in df.columns, "Quantity_KG column missing"
    
    # Check for missing values in critical columns
    critical_cols = ['Customer', 'Sale_Date', 'Quantity_KG', 'Revenue']
    for col in critical_cols:
        missing_pct = df[col].isnull().sum() / len(df) * 100
        if missing_pct > 10:
            raise ValueError(f"Too many missing values in {col}: {missing_pct:.1f}%")
    
    # Check date range
    df['Sale_Date'] = pd.to_datetime(df['Sale_Date'])
    date_range = (df['Sale_Date'].max() - df['Sale_Date'].min()).days
    if date_range < 90:
        raise ValueError(f"Insufficient data history: {date_range} days (need at least 90)")
    
    print(f"Data validation passed: {len(df)} records, {df['Customer'].nunique()} customers")
    return "Data validation successful"

def train_model():
    """Train the churn prediction model"""
    import sys
    import os
    
    # Add project directory to path
    project_dir = Variable.get("project_directory", default_var="/home/d4rk_m3ta/Desktop/PredictCustomer")
    sys.path.append(project_dir)
    
    # Import training function
    from train_churn_model import main as train_main
    
    # Set up arguments
    data_path = Variable.get("churn_data_path", default_var="menilinks_combined_profit_expense_data.csv")
    as_of_date = datetime.now().strftime('%Y-%m-%d')
    model_version = f"churn_rf_v{datetime.now().strftime('%Y%m%d')}"
    
    # Override sys.argv for training script
    original_argv = sys.argv
    sys.argv = [
        'train_churn_model.py',
        '--data_path', data_path,
        '--as_of_date', as_of_date,
        '--model_version', model_version,
        '--output_dir', project_dir
    ]
    
    try:
        # Run training
        train_main()
        print(f"Model training completed successfully: {model_version}")
        return model_version
    finally:
        # Restore original argv
        sys.argv = original_argv

def evaluate_model_performance():
    """Evaluate model performance and trigger alerts if needed"""
    import json
    import pandas as pd
    
    # Load training results
    results_path = "training_results.json"
    with open(results_path, 'r') as f:
        results = json.load(f)
    
    # Check performance metrics
    auc_score = results.get('final_auc', 0)
    cv_auc_mean = results.get('cv_auc_mean', 0)
    
    # Performance thresholds
    min_auc = 0.75
    min_cv_auc = 0.70
    
    # Check if performance is acceptable
    if auc_score < min_auc:
        raise ValueError(f"Model AUC score {auc_score:.3f} below threshold {min_auc}")
    
    if cv_auc_mean < min_cv_auc:
        raise ValueError(f"Cross-validation AUC {cv_auc_mean:.3f} below threshold {min_cv_auc}")
    
    # Log performance metrics
    print(f"Model performance acceptable:")
    print(f"  AUC Score: {auc_score:.4f}")
    print(f"  CV AUC Mean: {cv_auc_mean:.4f}")
    print(f"  Model Version: {results.get('model_version', 'unknown')}")
    
    return f"Performance check passed: AUC={auc_score:.3f}"

def deploy_model():
    """Deploy model to production"""
    import shutil
    import os
    
    # Source and destination paths
    source_dir = Variable.get("project_directory", default_var="/home/d4rk_m3ta/Desktop/PredictCustomer")
    prod_dir = Variable.get("production_model_dir", default_var="/opt/models/churn")
    
    # Model artifacts to deploy
    artifacts = [
        'churn_model.joblib',
        'scaler.joblib', 
        'churn_features.json',
        'training_results.json'
    ]
    
    # Create production directory if it doesn't exist
    os.makedirs(prod_dir, exist_ok=True)
    
    # Copy artifacts to production
    for artifact in artifacts:
        source_path = os.path.join(source_dir, artifact)
        dest_path = os.path.join(prod_dir, artifact)
        
        if os.path.exists(source_path):
            shutil.copy2(source_path, dest_path)
            print(f"Deployed {artifact} to production")
        else:
            raise FileNotFoundError(f"Model artifact not found: {source_path}")
    
    # Create deployment timestamp
    deployment_info = {
        'deployment_time': datetime.now().isoformat(),
        'model_version': 'churn_rf_v' + datetime.now().strftime('%Y%m%d'),
        'deployed_by': 'airflow'
    }
    
    with open(os.path.join(prod_dir, 'deployment_info.json'), 'w') as f:
        json.dump(deployment_info, f, indent=2)
    
    print("Model deployment completed successfully")
    return "Model deployed to production"

def generate_predictions():
    """Generate predictions for all customers"""
    import sys
    import os
    
    # Add project directory to path
    project_dir = Variable.get("project_directory", default_var="/home/d4rk_m3ta/Desktop/PredictCustomer")
    sys.path.append(project_dir)
    
    # Import prediction function
    from churn_service import ChurnModel, ChurnConfig
    
    # Load model
    config = ChurnConfig()
    model = ChurnModel(config)
    
    try:
        model.load_model('churn_model.joblib', 'scaler.joblib', 'churn_features.json')
    except FileNotFoundError:
        raise FileNotFoundError("Model artifacts not found. Run training first.")
    
    # Generate predictions for all customers
    data_path = Variable.get("churn_data_path", default_var="menilinks_combined_profit_expense_data.csv")
    as_of_date = datetime.now().strftime('%Y-%m-%d')
    
    # Get all unique customers
    import pandas as pd
    df = pd.read_csv(data_path)
    all_customers = df['Customer'].unique().tolist()
    
    # Make predictions
    predictions = model.predict_customers(data_path, all_customers, as_of_date)
    
    # Save predictions
    predictions_df = pd.DataFrame(predictions)
    output_path = os.path.join(project_dir, f'churn_predictions_{as_of_date}.csv')
    predictions_df.to_csv(output_path, index=False)
    
    # Generate summary
    high_risk_count = len(predictions_df[predictions_df['risk_segment'] == 'High'])
    total_customers = len(predictions_df)
    
    print(f"Predictions generated for {total_customers} customers")
    print(f"High-risk customers: {high_risk_count} ({high_risk_count/total_customers*100:.1f}%)")
    print(f"Predictions saved to: {output_path}")
    
    return f"Generated predictions for {total_customers} customers"

def send_notification(context):
    """Send notification about pipeline completion"""
    task_instance = context['task_instance']
    
    # Get task results
    validation_result = task_instance.xcom_pull(task_ids='validate_data')
    training_result = task_instance.xcom_pull(task_ids='train_model')
    performance_result = task_instance.xcom_pull(task_ids='evaluate_performance')
    deployment_result = task_instance.xcom_pull(task_ids='deploy_model')
    prediction_result = task_instance.xcom_pull(task_ids='generate_predictions')
    
    # Create notification message
    message = f"""
    Churn Model Training Pipeline Completed Successfully
    
    Execution Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    
    Results:
    - Data Validation: {validation_result}
    - Model Training: {training_result}
    - Performance Check: {performance_result}
    - Model Deployment: {deployment_result}
    - Predictions Generated: {prediction_result}
    
    The model has been successfully trained and deployed to production.
    """
    
    return message

# Task definitions
validate_data_task = PythonOperator(
    task_id='validate_data',
    python_callable=validate_data,
    dag=dag
)

train_model_task = PythonOperator(
    task_id='train_model',
    python_callable=train_model,
    dag=dag
)

evaluate_performance_task = PythonOperator(
    task_id='evaluate_performance',
    python_callable=evaluate_model_performance,
    dag=dag
)

deploy_model_task = PythonOperator(
    task_id='deploy_model',
    python_callable=deploy_model,
    dag=dag
)

generate_predictions_task = PythonOperator(
    task_id='generate_predictions',
    python_callable=generate_predictions,
    dag=dag
)

notification_task = EmailOperator(
    task_id='send_notification',
    to=['data-science@menilinks.com', 'operations@menilinks.com'],
    subject='Churn Model Training Pipeline Completed',
    html_content=send_notification,
    dag=dag
)

# Task dependencies
validate_data_task >> train_model_task >> evaluate_performance_task >> deploy_model_task >> generate_predictions_task >> notification_task

# Alternative: Skip deployment if performance is poor
# validate_data_task >> train_model_task >> evaluate_performance_task
# evaluate_performance_task >> deploy_model_task >> generate_predictions_task >> notification_task
# evaluate_performance_task >> notification_task  # If performance check fails

if __name__ == "__main__":
    # For local testing
    print("Airflow DAG definition loaded successfully")
    print("To use this DAG:")
    print("1. Copy this file to your Airflow dags folder")
    print("2. Set up Airflow variables for configuration")
    print("3. Ensure all dependencies are installed")
    print("4. The DAG will run automatically every Sunday at 2 AM")
