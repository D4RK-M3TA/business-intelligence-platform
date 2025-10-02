import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Load the data
df = pd.read_csv('menilinks_combined_profit_expense_data.csv')

# Convert date to datetime and extract features
df['Sale_Date'] = pd.to_datetime(df['Sale_Date'])
df['Year'] = df['Sale_Date'].dt.year
df['Month'] = df['Sale_Date'].dt.month
df['Day'] = df['Sale_Date'].dt.day

# Encode categorical variables
label_encoders = {}
categorical_cols = ['Customer', 'Material_Status']
for col in categorical_cols:
    label_encoders[col] = LabelEncoder()
    df[col] = label_encoders[col].fit_transform(df[col])

# Define features and targets
features = ['Customer', 'Material_Status', 'Quantity_KG', 'Sale_Price_per_KG', 
            'Cost_Price_per_KG', 'Year', 'Month', 'Day']

targets = {
    'Revenue': 'Revenue',
    'Gross_Profit': 'Gross_Profit',
    'Net_Profit': 'Net_Profit',
    'Total_Expense': 'Total_Expense'
}

# Split data into training and testing sets
X = df[features]
X_train, X_test = train_test_split(X, test_size=0.2, random_state=42)

# Create and train models
models = {}
predictions = {}
for target_name, target_col in targets.items():
    y = df[target_col]
    y_train = y[X_train.index]
    y_test = y[X_test.index]
    
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    models[target_name] = model
    
    # Make predictions
    y_pred = model.predict(X_test)
    predictions[target_name] = (y_test, y_pred)
    
    # Calculate metrics
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"\n{target_name} Model Performance:")
    print(f"Mean Squared Error: {mse:.2f}")
    print(f"R2 Score: {r2:.2f}")

# Feature importance analysis
def plot_feature_importance(model, title):
    importance = model.feature_importances_
    feature_names = features
    importance_df = pd.DataFrame({'Feature': feature_names, 'Importance': importance})
    importance_df = importance_df.sort_values('Importance', ascending=False)
    
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Importance', y='Feature', data=importance_df)
    plt.title(f'Feature Importance for {title}')
    plt.tight_layout()
    plt.savefig(f'{title.lower().replace(" ", "_")}_importance.png')
    plt.close()

# Plot feature importance for each model
for target_name, model in models.items():
    plot_feature_importance(model, target_name)

# Profit maximization insights
def analyze_profit_insights(df):
    # Calculate average profit margins by material status
    material_profits = df.groupby('Material_Status')['Net_Profit'].mean()
    print("\nAverage Net Profit by Material Status:")
    print(material_profits)
    
    # Analyze customer profitability
    customer_profits = df.groupby('Customer')['Net_Profit'].mean().sort_values(ascending=False)
    print("\nTop 5 Most Profitable Customers:")
    print(customer_profits.head())
    
    # Analyze expense components
    expense_components = ['Labor_Expense', 'Utilities_Expense', 'Maintenance_Expense', 
                         'Chemicals_Expense', 'Admin_Expense']
    expense_analysis = df[expense_components].mean()
    print("\nAverage Expense Components:")
    print(expense_analysis)
    
    # Calculate expense ratios
    total_expense = df['Total_Expense'].sum()
    expense_ratios = df[expense_components].sum() / total_expense
    print("\nExpense Component Ratios:")
    print(expense_ratios)

# Generate insights
analyze_profit_insights(df)

# Function to make future predictions
def make_future_predictions(model, customer, material_status, quantity, sale_price, cost_price, date):
    # Convert date to features
    date = pd.to_datetime(date)
    year = date.year
    month = date.month
    day = date.day
    
    # Encode categorical variables
    customer_encoded = label_encoders['Customer'].transform([customer])[0]
    material_encoded = label_encoders['Material_Status'].transform([material_status])[0]
    
    # Create feature array
    features = np.array([[customer_encoded, material_encoded, quantity, sale_price, 
                         cost_price, year, month, day]])
    
    # Make predictions
    predictions = {}
    for target_name, model in models.items():
        pred = model.predict(features)[0]
        predictions[target_name] = pred
    
    return predictions

# Example usage of future predictions
example_prediction = make_future_predictions(
    models['Net_Profit'],
    customer='Bucwa Business Trading Cc',
    material_status='Crushed',
    quantity=5000,
    sale_price=2500,
    cost_price=1500,
    date='2024-12-01'
)

print("\nExample Future Prediction:")
print(example_prediction)

# Save models for future use
import joblib
joblib.dump(models, 'sales_forecast_models.joblib')
joblib.dump(label_encoders, 'label_encoders.joblib') 