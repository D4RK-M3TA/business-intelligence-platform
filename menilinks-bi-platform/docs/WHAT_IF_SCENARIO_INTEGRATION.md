# What-If Scenario Integration

This document describes the integration of the What-If Scenario ML module into the Menilinks BI Platform.

## Overview

The What-If Scenario integration provides advanced scenario analysis capabilities using machine learning models to predict:
- Net Profit changes based on various business parameters
- Project Duration based on operational factors
- Impact of chrome ore price fluctuations
- Cost analysis and optimization recommendations

## Components

### 1. ML Module (`menilinks_ml_module.py`)
- **Location**: `backend/ml_models/menilinks_ml_module.py`
- **Purpose**: Core machine learning functionality for scenario analysis
- **Features**:
  - Random Forest models for profit and duration prediction
  - Feature engineering and data preprocessing
  - What-if scenario simulation
  - Model training and validation

### 2. Chrome Ore Price Data
- **Location**: `backend/ml_models/data/menilinks_chrome_ore_prices.csv`
- **Content**: Historical chrome ore prices in ZAR per tonne
- **Usage**: Used as input for price-based scenario analysis

### 3. What-If Service (`what_if_service.py`)
- **Location**: `backend/scenarios/what_if_service.py`
- **Purpose**: Django service layer that integrates ML module with the web application
- **Features**:
  - ML model initialization and management
  - Scenario analysis execution
  - Result caching and database storage
  - Error handling and logging

### 4. API Endpoints
- **Scenario Management**: `/api/v1/scenarios/scenarios/`
- **ML Model Info**: `/api/v1/scenarios/ml/model-info/`
- **Chrome Price Data**: `/api/v1/scenarios/data/chrome-prices/`
- **Scenario Analysis**: `/api/v1/scenarios/scenarios/{id}/run/`

### 5. Frontend Integration
- **Component**: `frontend/src/components/WhatIfScenario/WhatIfScenario.js`
- **Features**:
  - ML model performance display
  - Chrome price data visualization
  - Scenario creation and management
  - Real-time analysis results

## Setup Instructions

### 1. Initialize ML Models
```bash
cd backend
python manage.py initialize_what_if_models
```

### 2. Verify Data Files
Ensure the following files exist:
- `backend/ml_models/data/menilinks_chrome_ore_prices.csv`
- `backend/ml_models/data/menilinks_combined_profit_expense_data.csv`
- `backend/ml_models/data/menilinks_project_data.csv`

### 3. Test Integration
```bash
cd scripts
python test_what_if_integration.py
```

## Usage

### Creating a Scenario
1. Navigate to the What-If Scenario page in the frontend
2. Fill in scenario details (name, description)
3. Set parameter changes (Labor Expense, Utilities, etc.)
4. Click "Create Scenario"

### Running Analysis
1. Select a scenario from the list
2. Click "Run Analysis" button
3. View ML-powered predictions:
   - Net Profit
   - Project Duration
   - Total Cost
   - Analysis Status

### Understanding Results
- **Net Profit**: Predicted profit based on scenario parameters
- **Project Duration**: Estimated project completion time
- **Total Cost**: Calculated total operational costs
- **Model Performance**: R² scores and RMSE for model accuracy

## Model Details

### Profit Model
- **Algorithm**: Random Forest Regressor
- **Features**: 40+ engineered features including:
  - Financial ratios (profit margin, cost margin)
  - Operational metrics (labor ratio, utilities ratio)
  - Market factors (chrome price ratio, price volatility)
  - Temporal features (seasonal indicators, day of week)

### Duration Model
- **Algorithm**: Random Forest Regressor
- **Features**: Similar to profit model with focus on:
  - Quantity and complexity factors
  - Operational efficiency metrics
  - Resource utilization indicators

## API Reference

### GET `/api/v1/scenarios/ml/model-info/`
Returns ML model performance metrics and feature importance.

**Response**:
```json
{
  "model_performance": {
    "profit_model": {
      "r2_score": 0.85,
      "rmse": 1250.50,
      "mae": 890.25
    },
    "duration_model": {
      "r2_score": 0.78,
      "rmse": 2.5,
      "mae": 1.8
    }
  },
  "feature_importance": {
    "profit_model": {...},
    "duration_model": {...}
  }
}
```

### GET `/api/v1/scenarios/data/chrome-prices/`
Returns chrome ore price data and statistics.

**Response**:
```json
{
  "dates": ["2022-01-01", "2022-01-02", ...],
  "prices": [3249.01, 3058.52, ...],
  "total_records": 352,
  "date_range": {
    "start": "2022-01-01",
    "end": "2022-12-31"
  },
  "price_stats": {
    "min": 2314.08,
    "max": 3655.68,
    "mean": 3089.25,
    "std": 234.56
  }
}
```

### POST `/api/v1/scenarios/scenarios/{id}/run/`
Runs ML analysis for a specific scenario.

**Response**:
```json
{
  "status": "success",
  "scenario_id": "uuid",
  "results": {
    "scenario": {...},
    "predictions": {
      "net_profit": 12500.50,
      "project_duration": 15.2,
      "total_cost": 8750.25
    },
    "changes_applied": ["Labor_Expense", "Utilities_Expense"],
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

## Troubleshooting

### Common Issues

1. **ML Module Not Initialized**
   - Check if required data files exist
   - Run `python manage.py initialize_what_if_models`
   - Verify Python dependencies are installed

2. **Model Training Fails**
   - Ensure sufficient data in CSV files
   - Check for missing or corrupted data
   - Verify file permissions

3. **API Endpoints Not Responding**
   - Check Django server is running
   - Verify URL routing configuration
   - Check authentication requirements

### Logs
- Django logs: `backend/logs/django.log`
- ML module logs: Check console output during initialization

## Performance Considerations

- **Caching**: Analysis results are cached for 1 hour
- **Model Loading**: Models are loaded once at startup
- **Data Processing**: Large datasets are processed efficiently using pandas
- **Memory Usage**: Models and data are kept in memory for fast access

## Future Enhancements

1. **Additional Models**: Support for more prediction types
2. **Real-time Updates**: Live model retraining with new data
3. **Advanced Analytics**: Sensitivity analysis and Monte Carlo simulations
4. **Export Features**: PDF reports and Excel exports
5. **Collaboration**: Multi-user scenario sharing and comparison

## Support

For issues or questions regarding the What-If Scenario integration:
1. Check the troubleshooting section above
2. Review Django and ML module logs
3. Run the test script to verify functionality
4. Contact the development team with specific error messages 