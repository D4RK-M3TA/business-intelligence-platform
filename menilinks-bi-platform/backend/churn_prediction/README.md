# Customer Churn Prediction Module - Menilinks Mining Pty

A comprehensive machine learning solution for predicting customer churn and generating actionable retention recommendations for Menilinks Mining Pty.

## 🎯 Purpose

This module predicts which customers are likely to reduce volumes or stop buying (churn) in the next period and produces actionable, prioritized retention recommendations for at-risk customers.

## 🚀 Features

- **Advanced Feature Engineering**: RFM analysis, trend indicators, profitability metrics
- **Time-Aware Modeling**: Uses rolling historical windows for accurate predictions
- **SHAP Explanations**: Understandable AI with feature contribution analysis
- **Actionable Recommendations**: Prioritized retention strategies with ROI estimates
- **Comprehensive Visualizations**: Charts, graphs, and interactive dashboards
- **REST API**: Easy integration with existing systems
- **Comprehensive Testing**: Unit tests and integration tests
- **Production Ready**: Model versioning, logging, and monitoring

## 📋 Requirements

- Python 3.8+
- See `requirements.txt` for all dependencies

## 🛠️ Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd PredictCustomer
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Verify installation**:
```bash
python -c "import churn_service; print('Installation successful!')"
```

## 📊 Data Format

The module expects a CSV file with the following columns:
- `Sale_Date`: Date of sale (YYYY-MM-DD)
- `Customer`: Customer identifier
- `Material_Status`: Type of material (Crushed/Uncrushed/Tailings)
- `Quantity_KG`: Quantity in kilograms
- `Sale_Price_per_KG`: Sale price per kilogram
- `Cost_Price_per_KG`: Cost price per kilogram
- `Revenue`: Total revenue
- `Direct_Cost`: Direct costs
- `Gross_Profit`: Gross profit
- `Labor_Expense`: Labor expenses
- `Utilities_Expense`: Utilities expenses
- `Maintenance_Expense`: Maintenance expenses
- `Chemicals_Expense`: Chemicals expenses
- `Admin_Expense`: Administrative expenses
- `Total_Expense`: Total expenses
- `Net_Profit`: Net profit

## 🏃‍♂️ Quick Start

### 1. Training the Model

```python
from churn_service import train

# Train the model with default settings
model, results = train()

print(f"Model trained with AUC: {results['final_auc']:.4f}")
```

### 2. Making Predictions

```python
from churn_service import predict_customers

# Predict churn for specific customers
customer_ids = ['Customer1', 'Customer2', 'Customer3']
predictions = predict_customers(customer_ids, '2024-12-01')

for pred in predictions:
    print(f"Customer: {pred['customer_id']}")
    print(f"Churn Probability: {pred['churn_probability']:.1%}")
    print(f"Risk Segment: {pred['risk_segment']}")
    print(f"Top Driver: {pred['top_drivers'][0]['feature']}")
    print(f"Recommendation: {pred['recommendations'][0]['action']}")
    print("---")
```

### 3. Running the Complete Analysis

```bash
python example_usage.py
```

This will run the complete pipeline including:
- Data exploration
- Model training
- Predictions
- Business impact analysis
- **Comprehensive visualizations**

### 4. Generating Visualizations

```bash
# Generate all charts and dashboards
python simple_visualization.py

# View results
firefox charts/interactive_dashboard.html
firefox charts/visualization_report.html
```

**Generated Visualizations:**
- **Risk Analysis**: Customer risk distribution and probability analysis
- **Business Impact**: Cost vs revenue analysis with ROI calculations
- **Temporal Analysis**: Monthly trends and patterns
- **Interactive Dashboard**: Clickable charts with drill-down capabilities
- **Comprehensive Report**: Professional HTML report with embedded charts
- Feature engineering
- Model training
- Predictions for all customers
- Business impact analysis

## 🔧 Configuration

The model behavior can be customized through the `ChurnConfig` class:

```python
from churn_service import ChurnConfig

config = ChurnConfig(
    feature_window_days=90,        # Days of historical data to use
    prediction_window_days=30,     # Days ahead to predict
    churn_volume_threshold=0.5,    # 50% volume reduction = churn
    high_risk_threshold=0.7,       # Probability threshold for high risk
    medium_risk_threshold=0.4,     # Probability threshold for medium risk
    random_state=42
)
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
python -m pytest test_churn_model.py -v
```

Or run specific test classes:

```bash
python -m pytest test_churn_model.py::TestChurnModel -v
```

## 🌐 API Integration

### Django REST API

The module includes Django views for easy integration:

```python
# urls.py
from django.urls import path
from . import django_views

urlpatterns = [
    path('api/predict-churn/', django_views.predict_churn, name='predict_churn'),
    path('api/predict-churn-batch/', django_views.predict_churn_batch, name='predict_churn_batch'),
    path('api/churn-metrics/', django_views.churn_metrics, name='churn_metrics'),
    path('api/retrain-model/', django_views.retrain_model, name='retrain_model'),
    path('api/health/', django_views.health_check, name='health_check'),
]
```

### API Endpoints

#### 1. Predict Churn
```http
POST /api/predict-churn/
Content-Type: application/json

{
    "customer_ids": ["Customer1", "Customer2"],
    "as_of_date": "2024-12-01"
}
```

#### 2. Batch Prediction
```http
POST /api/predict-churn-batch/
Content-Type: multipart/form-data

file: customers.csv
as_of_date: 2024-12-01
```

#### 3. Model Metrics
```http
GET /api/churn-metrics/
```

#### 4. Retrain Model
```http
POST /api/retrain-model/
Content-Type: application/json

{
    "data_path": "path/to/new/data.csv",
    "as_of_date": "2024-12-01",
    "model_version": "churn_rf_v1.1"
}
```

## 📈 Model Performance

The model typically achieves:
- **AUC Score**: 0.80-0.90
- **Precision**: 0.75-0.85
- **Recall**: 0.80-0.90
- **F1 Score**: 0.80-0.85

## 🔍 Feature Engineering

The module creates comprehensive features including:

### Recency Features
- `days_since_last_purchase`: Days since customer's last order

### Frequency Features
- `orders_last_30d`: Number of orders in last 30 days
- `orders_last_90d`: Number of orders in last 90 days
- `orders_last_180d`: Number of orders in last 180 days

### Monetary Features
- `revenue_last_30d`: Revenue in last 30 days
- `revenue_last_90d`: Revenue in last 90 days
- `avg_order_value_30d`: Average order value in last 30 days

### Trend Features
- `pct_change_volume_30d_vs_90d`: Volume change percentage
- `pct_change_revenue_30d_vs_90d`: Revenue change percentage

### Profitability Features
- `avg_margin_per_kg_30d`: Average margin per kilogram
- `total_profit_30d`: Total profit in last 30 days
- `avg_profit_per_order_30d`: Average profit per order

### Behavioral Features
- `customer_tenure_days`: Customer relationship duration
- `material_diversity`: Number of different materials purchased
- `volume_volatility`: Volume consistency measure

## 🎯 Business Rules

The recommendation engine implements the following business rules:

### High-Risk Triggers
- No purchase for > 30 days
- Volume decline > 20%
- Low margin customers (< 500 ZAR/kg)

### Retention Strategies
1. **Immediate Contact**: For customers with no recent activity
2. **Volume-Based Pricing**: For customers with declining volumes
3. **Margin Optimization**: For low-margin customers
4. **Onboarding Support**: For new customers

### ROI Calculation
Each recommendation includes:
- Estimated retention cost
- Expected recovered revenue
- Calculated ROI

## 🔄 Production Deployment

### 1. Airflow Integration

Create an Airflow DAG for automated training:

```python
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from datetime import datetime, timedelta

def train_churn_model():
    from train_churn_model import main
    main()

default_args = {
    'owner': 'data-science',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'churn_model_training',
    default_args=default_args,
    description='Weekly churn model training',
    schedule_interval='0 2 * * 0',  # Every Sunday at 2 AM
    catchup=False
)

train_task = PythonOperator(
    task_id='train_churn_model',
    python_callable=train_churn_model,
    dag=dag
)
```

### 2. Monitoring

Set up monitoring for:
- Model performance metrics
- Prediction accuracy
- API response times
- Data quality issues

### 3. Model Versioning

The system automatically tracks:
- Model version
- Training date
- Performance metrics
- Feature importance

## 📊 Output Files

After training, the following files are generated:

- `churn_model.joblib`: Trained model
- `scaler.joblib`: Feature scaler
- `churn_features.json`: Feature configuration
- `training_results.json`: Training metrics
- `churn_predictions.csv`: Predictions for all customers
- `training.log`: Training logs

## 🔧 Troubleshooting

### Common Issues

1. **Memory Issues**: Reduce `feature_window_days` or use smaller datasets
2. **Poor Performance**: Check data quality and feature engineering
3. **API Errors**: Verify model artifacts exist and are accessible

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📚 Documentation

- [API Reference](docs/api_reference.md)
- [Model Architecture](docs/model_architecture.md)
- [Business Rules](docs/business_rules.md)
- [Deployment Guide](docs/deployment.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Email: support@menilinks.com
- Documentation: [docs.menilinks.com](https://docs.menilinks.com)
- Issues: [GitHub Issues](https://github.com/menilinks/churn-prediction/issues)

## 🔄 Version History

- **v1.0.0**: Initial release with basic churn prediction
- **v1.1.0**: Added SHAP explanations and recommendations
- **v1.2.0**: Enhanced feature engineering and API endpoints
- **v1.3.0**: Added comprehensive testing and monitoring

---

**Note**: This module is designed specifically for Menilinks Mining Pty's business context. Adjust thresholds and business rules according to your specific requirements.
