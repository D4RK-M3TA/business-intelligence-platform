#!/bin/bash

# Customer Churn Prediction Module - Quick Start Script
# This script sets up the environment and runs the complete workflow

echo "============================================================"
echo "CUSTOMER CHURN PREDICTION - QUICK START"
echo "============================================================"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if data file exists
if [ ! -f "menilinks_combined_profit_expense_data.csv" ]; then
    echo "❌ Data file not found: menilinks_combined_profit_expense_data.csv"
    echo "Please ensure the data file is in the current directory."
    exit 1
fi

# Run the complete workflow
echo "🚀 Running complete churn prediction workflow..."
python3 example_usage.py

# Check if workflow completed successfully
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ WORKFLOW COMPLETED SUCCESSFULLY!"
    echo ""
    echo "📊 Generated files:"
    echo "  - churn_model.joblib: Trained model"
    echo "  - scaler.joblib: Feature scaler"
    echo "  - churn_features.json: Feature configuration"
    echo "  - example_predictions.csv: Customer predictions"
    echo "  - example_summary.json: Summary report"
    echo ""
    echo "📋 Next steps:"
    echo "  1. Review predictions in example_predictions.csv"
    echo "  2. Implement retention strategies"
    echo "  3. Set up automated training with Airflow"
    echo "  4. Integrate with your Django application"
    echo ""
    echo "📚 For more information, see README.md"
else
    echo "❌ Workflow failed. Check the error messages above."
    exit 1
fi
