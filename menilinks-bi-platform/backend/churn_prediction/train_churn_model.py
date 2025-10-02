#!/usr/bin/env python3
"""
Training Pipeline for Customer Churn Prediction Model
Includes grid search, cross-validation, and model evaluation
"""

import pandas as pd
import numpy as np
import joblib
import json
import logging
from datetime import datetime
import argparse
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV, RandomizedSearchCV
from sklearn.metrics import roc_auc_score, precision_recall_fscore_support, classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight
import xgboost as xgb
import shap

from churn_service import ChurnModel, ChurnConfig, ChurnFeatureEngineer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('training.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def load_and_prepare_data(data_path: str, as_of_date: str, config: ChurnConfig):
    """Load and prepare data for training"""
    logger.info(f"Loading data from {data_path}")
    
    df = pd.read_csv(data_path)
    logger.info(f"Loaded {len(df)} records with {len(df['Customer'].unique())} unique customers")
    
    # Create feature engineer
    feature_engineer = ChurnFeatureEngineer(config)
    
    # Create target variable
    target_df = feature_engineer.create_target_variable(df, as_of_date)
    logger.info(f"Created target variable. Churn rate: {target_df['churn_label'].mean():.2%}")
    
    # Engineer features
    features_df = feature_engineer.engineer_features(df, as_of_date)
    logger.info(f"Engineered {len(features_df.columns)} features")
    
    # Merge features with target
    model_data = features_df.merge(target_df[['Customer', 'churn_label', 'volume_change_pct']], 
                                 on='Customer', how='inner')
    
    # Prepare features
    X, feature_cols = feature_engineer.prepare_features(model_data)
    y_binary = model_data['churn_label']
    y_regression = model_data['volume_change_pct']
    
    logger.info(f"Final dataset: {len(X)} samples, {len(feature_cols)} features")
    logger.info(f"Class distribution: {y_binary.value_counts().to_dict()}")
    
    return X, y_binary, y_regression, feature_cols, feature_engineer

def perform_grid_search(X, y, feature_cols, config: ChurnConfig):
    """Perform hyperparameter tuning with grid search"""
    logger.info("Starting hyperparameter tuning...")
    
    # Define parameter grids
    rf_param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [5, 10, 15, None],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4],
        'max_features': ['sqrt', 'log2', None]
    }
    
    xgb_param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [3, 6, 9],
        'learning_rate': [0.01, 0.1, 0.2],
        'subsample': [0.8, 0.9, 1.0],
        'colsample_bytree': [0.8, 0.9, 1.0],
        'reg_alpha': [0, 0.1, 0.5],
        'reg_lambda': [0, 0.1, 0.5]
    }
    
    # Handle class imbalance
    class_weights = compute_class_weight(
        'balanced', 
        classes=np.unique(y), 
        y=y
    )
    class_weight_dict = dict(zip(np.unique(y), class_weights))
    
    # Time series cross-validation
    tscv = TimeSeriesSplit(n_splits=config.cv_folds)
    
    # Random Forest Grid Search
    rf_model = RandomForestClassifier(
        class_weight=class_weight_dict,
        random_state=config.random_state,
        n_jobs=-1
    )
    
    rf_grid_search = GridSearchCV(
        estimator=rf_model,
        param_grid=rf_param_grid,
        cv=tscv,
        scoring='roc_auc',
        n_jobs=-1,
        verbose=1
    )
    
    logger.info("Training Random Forest with grid search...")
    rf_grid_search.fit(X, y)
    
    # XGBoost Grid Search
    xgb_model = xgb.XGBClassifier(
        scale_pos_weight=len(y[y==0]) / len(y[y==1]),
        random_state=config.random_state,
        eval_metric='auc',
        use_label_encoder=False
    )
    
    xgb_grid_search = GridSearchCV(
        estimator=xgb_model,
        param_grid=xgb_param_grid,
        cv=tscv,
        scoring='roc_auc',
        n_jobs=-1,
        verbose=1
    )
    
    logger.info("Training XGBoost with grid search...")
    xgb_grid_search.fit(X, y)
    
    # Compare models
    models = {
        'random_forest': {
            'model': rf_grid_search.best_estimator_,
            'best_score': rf_grid_search.best_score_,
            'best_params': rf_grid_search.best_params_
        },
        'xgboost': {
            'model': xgb_grid_search.best_estimator_,
            'best_score': xgb_grid_search.best_score_,
            'best_params': xgb_grid_search.best_params_
        }
    }
    
    logger.info(f"Random Forest best CV score: {rf_grid_search.best_score_:.4f}")
    logger.info(f"XGBoost best CV score: {xgb_grid_search.best_score_:.4f}")
    
    # Select best model
    best_model_name = max(models.keys(), key=lambda k: models[k]['best_score'])
    best_model = models[best_model_name]['model']
    
    logger.info(f"Selected {best_model_name} as best model")
    
    return best_model, models

def evaluate_model(model, X, y, feature_cols, model_name: str):
    """Evaluate model performance"""
    logger.info(f"Evaluating {model_name}...")
    
    # Make predictions
    y_pred_proba = model.predict_proba(X)[:, 1]
    y_pred = model.predict(X)
    
    # Calculate metrics
    auc_score = roc_auc_score(y, y_pred_proba)
    precision, recall, f1, _ = precision_recall_fscore_support(y, y_pred, average='binary')
    
    # Classification report
    class_report = classification_report(y, y_pred, output_dict=True)
    
    # Confusion matrix
    cm = confusion_matrix(y, y_pred)
    
    # Feature importance
    if hasattr(model, 'feature_importances_'):
        feature_importance = pd.DataFrame({
            'feature': feature_cols,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
    else:
        feature_importance = pd.DataFrame({
            'feature': feature_cols,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
    
    # SHAP values
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X)
    
    # Calculate mean absolute SHAP values for feature importance
    mean_shap_values = np.mean(np.abs(shap_values), axis=0)
    shap_importance = pd.DataFrame({
        'feature': feature_cols,
        'shap_importance': mean_shap_values
    }).sort_values('shap_importance', ascending=False)
    
    results = {
        'model_name': model_name,
        'auc_score': auc_score,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'classification_report': class_report,
        'confusion_matrix': cm.tolist(),
        'feature_importance': feature_importance.to_dict('records'),
        'shap_importance': shap_importance.to_dict('records'),
        'n_samples': len(X),
        'n_features': len(feature_cols)
    }
    
    logger.info(f"AUC Score: {auc_score:.4f}")
    logger.info(f"Precision: {precision:.4f}")
    logger.info(f"Recall: {recall:.4f}")
    logger.info(f"F1 Score: {f1:.4f}")
    
    return results, explainer

def save_model_artifacts(model, feature_engineer, feature_cols, results, 
                        model_path: str, scaler_path: str, features_path: str, 
                        results_path: str, model_version: str):
    """Save all model artifacts"""
    logger.info("Saving model artifacts...")
    
    # Save model
    joblib.dump(model, model_path)
    
    # Save scaler
    joblib.dump(feature_engineer.scaler, scaler_path)
    
    # Save feature configuration
    feature_config = {
        'feature_columns': feature_cols,
        'label_encoders': feature_engineer.label_encoders,
        'model_version': model_version,
        'training_date': datetime.now().isoformat(),
        'model_type': type(model).__name__
    }
    
    with open(features_path, 'w') as f:
        json.dump(feature_config, f, indent=2)
    
    # Save training results
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    logger.info("Model artifacts saved successfully")

def main():
    """Main training function"""
    parser = argparse.ArgumentParser(description='Train Customer Churn Prediction Model')
    parser.add_argument('--data_path', default='menilinks_combined_profit_expense_data.csv',
                       help='Path to the data CSV file')
    parser.add_argument('--as_of_date', default='2024-12-01',
                       help='As-of date for training (YYYY-MM-DD)')
    parser.add_argument('--model_version', default='churn_rf_v1.0',
                       help='Model version identifier')
    parser.add_argument('--output_dir', default='.',
                       help='Output directory for model artifacts')
    
    args = parser.parse_args()
    
    # Configuration
    config = ChurnConfig()
    
    logger.info("Starting Customer Churn Model Training")
    logger.info(f"Data path: {args.data_path}")
    logger.info(f"As-of date: {args.as_of_date}")
    logger.info(f"Model version: {args.model_version}")
    
    try:
        # Load and prepare data
        X, y_binary, y_regression, feature_cols, feature_engineer = load_and_prepare_data(
            args.data_path, args.as_of_date, config
        )
        
        # Perform hyperparameter tuning
        best_model, all_models = perform_grid_search(X, y_binary, feature_cols, config)
        
        # Evaluate best model
        results, explainer = evaluate_model(best_model, X, y_binary, feature_cols, 
                                          type(best_model).__name__)
        
        # Add grid search results to results
        results['grid_search_results'] = {
            name: {
                'best_score': model_info['best_score'],
                'best_params': model_info['best_params']
            }
            for name, model_info in all_models.items()
        }
        
        # Save model artifacts
        model_path = f"{args.output_dir}/churn_model.joblib"
        scaler_path = f"{args.output_dir}/scaler.joblib"
        features_path = f"{args.output_dir}/churn_features.json"
        results_path = f"{args.output_dir}/training_results.json"
        
        save_model_artifacts(best_model, feature_engineer, feature_cols, results,
                           model_path, scaler_path, features_path, results_path, 
                           args.model_version)
        
        # Print summary
        print("\n" + "="*50)
        print("TRAINING SUMMARY")
        print("="*50)
        print(f"Model Version: {args.model_version}")
        print(f"Training Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Best Model: {type(best_model).__name__}")
        print(f"AUC Score: {results['auc_score']:.4f}")
        print(f"Precision: {results['precision']:.4f}")
        print(f"Recall: {results['recall']:.4f}")
        print(f"F1 Score: {results['f1_score']:.4f}")
        print(f"Number of samples: {results['n_samples']}")
        print(f"Number of features: {results['n_features']}")
        
        print("\nTop 10 Features by Importance:")
        for i, feature in enumerate(results['feature_importance'][:10]):
            print(f"{i+1:2d}. {feature['feature']}: {feature['importance']:.4f}")
        
        print("\nModel artifacts saved to:")
        print(f"  Model: {model_path}")
        print(f"  Scaler: {scaler_path}")
        print(f"  Features: {features_path}")
        print(f"  Results: {results_path}")
        
        logger.info("Training completed successfully!")
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()
