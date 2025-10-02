"""
Simple Visualization Script for Customer Churn Prediction
Generates basic charts and graphs for analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import os

# Set plotting style
plt.style.use('default')
sns.set_palette("husl")

def create_simple_charts(predictions_df, data_df, output_dir='charts'):
    """Create simple but effective visualizations"""
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    print("📊 Creating simple visualizations...")
    
    # 1. Risk Distribution Pie Chart
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Risk distribution
    risk_counts = predictions_df['risk_segment'].value_counts()
    colors = ['red', 'orange', 'green']
    axes[0, 0].pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%', colors=colors)
    axes[0, 0].set_title('Customer Risk Distribution', fontsize=14, fontweight='bold')
    
    # Churn probability distribution
    axes[0, 1].hist(predictions_df['churn_probability'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
    axes[0, 1].set_title('Churn Probability Distribution', fontsize=14, fontweight='bold')
    axes[0, 1].set_xlabel('Churn Probability')
    axes[0, 1].set_ylabel('Number of Customers')
    
    # Risk vs customer count
    axes[1, 0].bar(risk_counts.index, risk_counts.values, color=colors)
    axes[1, 0].set_title('Number of Customers by Risk Level', fontsize=14, fontweight='bold')
    axes[1, 0].set_ylabel('Number of Customers')
    
    # Risk percentage
    risk_percentages = (risk_counts / len(predictions_df)) * 100
    axes[1, 1].bar(risk_percentages.index, risk_percentages.values, color=colors)
    axes[1, 1].set_title('Percentage of Customers by Risk Level', fontsize=14, fontweight='bold')
    axes[1, 1].set_ylabel('Percentage (%)')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/risk_analysis.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    # 2. Business Impact Chart
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    
    # Extract business metrics from high-risk customers
    high_risk = predictions_df[predictions_df['risk_segment'] == 'High']
    
    total_costs = []
    total_revenues = []
    
    # Calculate business impact from the summary data
    # Since recommendations are stored as strings in CSV, we'll use summary data
    try:
        # Try to load summary data
        with open('example_summary.json', 'r') as f:
            import json
            summary_data = json.load(f)
            total_cost = summary_data['business_impact']['total_retention_cost']
            total_revenue = summary_data['business_impact']['expected_recovered_revenue']
            total_costs = [total_cost]
            total_revenues = [total_revenue]
    except:
        # Fallback: estimate based on number of high-risk customers
        total_costs = [len(high_risk) * 25000]  # Estimate ZAR 25,000 per customer
        total_revenues = [len(high_risk) * 150000]  # Estimate ZAR 150,000 per customer
    
    if total_costs and total_revenues:
        # Cost vs Revenue
        axes[0].bar(['Total Cost', 'Expected Revenue'], 
                   [sum(total_costs), sum(total_revenues)], 
                   color=['red', 'green'])
        axes[0].set_title('Total Retention Cost vs Expected Revenue', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Amount (ZAR)')
        
        # ROI Analysis
        total_roi = sum(total_revenues) - sum(total_costs)
        roi_percentage = (total_roi / sum(total_costs)) * 100 if sum(total_costs) > 0 else 0
        
        axes[1].pie([sum(total_costs), total_roi], 
                   labels=['Cost', 'ROI'], autopct='%1.1f%%',
                   colors=['red', 'green'])
        axes[1].set_title(f'Cost vs ROI (ROI: {roi_percentage:.1f}%)', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/business_impact.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    # 3. Customer Analysis Chart
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Convert date column
    data_df['Sale_Date'] = pd.to_datetime(data_df['Sale_Date'])
    
    # Monthly revenue trend
    monthly_data = data_df.groupby(data_df['Sale_Date'].dt.to_period('M')).agg({
        'Revenue': 'sum',
        'Quantity_KG': 'sum',
        'Customer': 'nunique'
    }).reset_index()
    
    axes[0, 0].plot(range(len(monthly_data)), monthly_data['Revenue'], marker='o', linewidth=2, markersize=6)
    axes[0, 0].set_title('Monthly Revenue Trend', fontsize=14, fontweight='bold')
    axes[0, 0].set_xlabel('Month')
    axes[0, 0].set_ylabel('Revenue (ZAR)')
    axes[0, 0].grid(True, alpha=0.3)
    
    # Monthly volume trend
    axes[0, 1].plot(range(len(monthly_data)), monthly_data['Quantity_KG'], marker='o', color='green', linewidth=2, markersize=6)
    axes[0, 1].set_title('Monthly Volume Trend', fontsize=14, fontweight='bold')
    axes[0, 1].set_xlabel('Month')
    axes[0, 1].set_ylabel('Volume (KG)')
    axes[0, 1].grid(True, alpha=0.3)
    
    # Monthly customer count
    axes[1, 0].plot(range(len(monthly_data)), monthly_data['Customer'], marker='o', color='orange', linewidth=2, markersize=6)
    axes[1, 0].set_title('Monthly Active Customers', fontsize=14, fontweight='bold')
    axes[1, 0].set_xlabel('Month')
    axes[1, 0].set_ylabel('Number of Customers')
    axes[1, 0].grid(True, alpha=0.3)
    
    # Revenue per customer
    monthly_data['revenue_per_customer'] = monthly_data['Revenue'] / monthly_data['Customer']
    axes[1, 1].plot(range(len(monthly_data)), monthly_data['revenue_per_customer'], marker='o', color='purple', linewidth=2, markersize=6)
    axes[1, 1].set_title('Monthly Revenue per Customer', fontsize=14, fontweight='bold')
    axes[1, 1].set_xlabel('Month')
    axes[1, 1].set_ylabel('Revenue per Customer (ZAR)')
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/temporal_analysis.png", dpi=300, bbox_inches='tight')
    plt.show()
    
    # 4. Interactive Dashboard
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            'Customer Risk Distribution', 'Churn Probability by Risk Level',
            'Monthly Revenue Trend', 'Business Impact Summary'
        ),
        specs=[
            [{"type": "pie"}, {"type": "box"}],
            [{"type": "scatter"}, {"type": "bar"}]
        ]
    )
    
    # Risk Distribution
    fig.add_trace(
        go.Pie(labels=risk_counts.index, values=risk_counts.values, name="Risk Distribution"),
        row=1, col=1
    )
    
    # Churn Probability by Risk Level
    for segment in ['High', 'Medium', 'Low']:
        segment_data = predictions_df[predictions_df['risk_segment'] == segment]['churn_probability']
        if len(segment_data) > 0:
            fig.add_trace(
                go.Box(y=segment_data, name=segment, boxpoints='all'),
                row=1, col=2
            )
    
    # Monthly Revenue Trend
    fig.add_trace(
        go.Scatter(x=list(range(len(monthly_data))), y=monthly_data['Revenue'],
                  mode='lines+markers', name="Monthly Revenue"),
        row=2, col=1
    )
    
    # Business Impact
    if total_costs and total_revenues:
        fig.add_trace(
            go.Bar(x=['Retention Cost', 'Expected Revenue', 'ROI'], 
                   y=[sum(total_costs), sum(total_revenues), sum(total_revenues) - sum(total_costs)],
                   name="Business Impact"),
            row=2, col=2
        )
    
    # Update layout
    fig.update_layout(
        height=800, width=1200,
        title_text="Customer Churn Prediction Dashboard",
        showlegend=True
    )
    
    # Save interactive dashboard
    fig.write_html(f"{output_dir}/interactive_dashboard.html")
    # Skip PNG generation if Chrome is not available
    try:
        fig.write_image(f"{output_dir}/dashboard.png", width=1200, height=800)
    except Exception as e:
        print(f"⚠️  Could not generate PNG dashboard: {e}")
        print("   HTML dashboard is still available")
    
    # 5. Create summary report
    report_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Customer Churn Prediction - Visualization Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
            .header {{ background-color: #2c3e50; color: white; padding: 20px; border-radius: 10px; text-align: center; }}
            .section {{ margin: 20px 0; padding: 20px; background-color: white; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
            .chart {{ text-align: center; margin: 20px 0; }}
            .summary {{ background-color: #e8f4f8; padding: 20px; border-radius: 10px; border-left: 5px solid #3498db; }}
            .metric {{ display: inline-block; margin: 10px; padding: 15px; background-color: #ecf0f1; border-radius: 5px; text-align: center; }}
            .metric-value {{ font-size: 24px; font-weight: bold; color: #2c3e50; }}
            .metric-label {{ font-size: 12px; color: #7f8c8d; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Customer Churn Prediction - Visualization Report</h1>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <h2>Executive Summary</h2>
            <div class="metric">
                <div class="metric-value">{len(predictions_df)}</div>
                <div class="metric-label">Total Customers</div>
            </div>
            <div class="metric">
                <div class="metric-value">{len(predictions_df[predictions_df['risk_segment'] == 'High'])}</div>
                <div class="metric-label">High-Risk Customers</div>
            </div>
            <div class="metric">
                <div class="metric-value">{predictions_df['churn_probability'].mean():.1%}</div>
                <div class="metric-label">Avg Churn Probability</div>
            </div>
            <div class="metric">
                <div class="metric-value">ZAR {sum(total_costs):,.0f}</div>
                <div class="metric-label">Total Retention Cost</div>
            </div>
            <div class="metric">
                <div class="metric-value">ZAR {sum(total_revenues):,.0f}</div>
                <div class="metric-label">Expected Revenue</div>
            </div>
        </div>
        
        <div class="section">
            <h2>Risk Analysis</h2>
            <div class="chart">
                <img src="risk_analysis.png" alt="Risk Analysis" style="max-width: 100%; border-radius: 5px;">
            </div>
        </div>
        
        <div class="section">
            <h2>Business Impact Analysis</h2>
            <div class="chart">
                <img src="business_impact.png" alt="Business Impact" style="max-width: 100%; border-radius: 5px;">
            </div>
        </div>
        
        <div class="section">
            <h2>Temporal Analysis</h2>
            <div class="chart">
                <img src="temporal_analysis.png" alt="Temporal Analysis" style="max-width: 100%; border-radius: 5px;">
            </div>
        </div>
        
        <div class="section">
            <h2>Interactive Dashboard</h2>
            <p><a href="interactive_dashboard.html" target="_blank" style="color: #3498db; text-decoration: none; font-weight: bold;">📊 Open Interactive Dashboard</a></p>
            <div class="chart">
                <img src="dashboard.png" alt="Dashboard" style="max-width: 100%; border-radius: 5px;">
            </div>
        </div>
    </body>
    </html>
    """
    
    with open(f"{output_dir}/visualization_report.html", 'w') as f:
        f.write(report_html)
    
    print(f"✅ All charts generated and saved to '{output_dir}/' directory")
    print("📊 Generated files:")
    print("  - risk_analysis.png")
    print("  - business_impact.png")
    print("  - temporal_analysis.png")
    print("  - interactive_dashboard.html")
    print("  - interactive_dashboard.html")
    print("  - visualization_report.html")
    print("  - dashboard.png (if Chrome is available)")
    
    return True

if __name__ == "__main__":
    # Load data
    predictions_df = pd.read_csv('example_predictions.csv')
    data_df = pd.read_csv('menilinks_combined_profit_expense_data.csv')
    
    # Create visualizations
    create_simple_charts(predictions_df, data_df, 'charts')
