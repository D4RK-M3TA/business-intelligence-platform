"""
Visualization Service for Customer Churn Prediction
Generates comprehensive charts and graphs for analysis and reporting
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Set plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class ChurnVisualizer:
    """Comprehensive visualization service for churn prediction results"""
    
    def __init__(self, output_dir='charts'):
        self.output_dir = output_dir
        import os
        os.makedirs(output_dir, exist_ok=True)
        
    def create_comprehensive_dashboard(self, predictions_df, training_results, data_df, 
                                     feature_importance_df, customer_stats_df):
        """Create a comprehensive dashboard with all visualizations"""
        
        # Create subplots for dashboard
        fig = make_subplots(
            rows=4, cols=2,
            subplot_titles=(
                'Customer Risk Distribution', 'Churn Probability Distribution',
                'Feature Importance', 'Revenue vs Risk Level',
                'Customer Tenure Analysis', 'Volume Trends by Risk',
                'Business Impact Analysis', 'Recommendation ROI'
            ),
            specs=[
                [{"type": "pie"}, {"type": "histogram"}],
                [{"type": "bar"}, {"type": "scatter"}],
                [{"type": "bar"}, {"type": "box"}],
                [{"type": "bar"}, {"type": "bar"}]
            ]
        )
        
        # 1. Risk Distribution Pie Chart
        risk_counts = predictions_df['risk_segment'].value_counts()
        fig.add_trace(
            go.Pie(labels=risk_counts.index, values=risk_counts.values, name="Risk Distribution"),
            row=1, col=1
        )
        
        # 2. Churn Probability Distribution
        fig.add_trace(
            go.Histogram(x=predictions_df['churn_probability'], name="Churn Probability"),
            row=1, col=2
        )
        
        # 3. Feature Importance
        top_features = feature_importance_df.head(10)
        fig.add_trace(
            go.Bar(x=top_features['importance'], y=top_features['feature'], 
                   orientation='h', name="Feature Importance"),
            row=2, col=1
        )
        
        # 4. Revenue vs Risk Level
        risk_revenue = predictions_df.groupby('risk_segment')['churn_probability'].mean()
        fig.add_trace(
            go.Scatter(x=risk_revenue.index, y=risk_revenue.values, 
                      mode='markers+text', text=risk_revenue.values.round(3),
                      name="Risk vs Probability"),
            row=2, col=2
        )
        
        # 5. Customer Tenure Analysis
        tenure_data = customer_stats_df['customer_tenure_days']
        fig.add_trace(
            go.Histogram(x=tenure_data, name="Customer Tenure"),
            row=3, col=1
        )
        
        # 6. Volume Trends by Risk
        risk_volume = predictions_df.groupby('risk_segment').size()
        fig.add_trace(
            go.Box(x=predictions_df['risk_segment'], y=predictions_df['churn_probability'],
                   name="Volume by Risk"),
            row=3, col=2
        )
        
        # 7. Business Impact
        high_risk = predictions_df[predictions_df['risk_segment'] == 'High']
        total_cost = sum([sum([rec['estimated_cost_zar'] for rec in customer['recommendations']]) 
                         for _, customer in high_risk.iterrows()])
        total_revenue = sum([sum([rec['expected_recovered_revenue_zar'] for rec in customer['recommendations']]) 
                           for _, customer in high_risk.iterrows()])
        
        fig.add_trace(
            go.Bar(x=['Retention Cost', 'Expected Revenue'], 
                   y=[total_cost, total_revenue], name="Business Impact"),
            row=4, col=1
        )
        
        # 8. ROI Analysis
        roi_data = []
        for _, customer in high_risk.iterrows():
            for rec in customer['recommendations']:
                roi = rec['expected_recovered_revenue_zar'] - rec['estimated_cost_zar']
                roi_data.append(roi)
        
        fig.add_trace(
            go.Bar(x=['Average ROI per Recommendation'], 
                   y=[np.mean(roi_data) if roi_data else 0], name="ROI"),
            row=4, col=2
        )
        
        # Update layout
        fig.update_layout(
            height=1200, width=1200,
            title_text="Customer Churn Prediction Dashboard",
            showlegend=False
        )
        
        # Save dashboard
        fig.write_html(f"{self.output_dir}/churn_dashboard.html")
        fig.write_image(f"{self.output_dir}/churn_dashboard.png", width=1200, height=1200)
        
        return fig
    
    def create_risk_analysis_charts(self, predictions_df):
        """Create detailed risk analysis charts"""
        
        # 1. Risk Distribution
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Risk segment distribution
        risk_counts = predictions_df['risk_segment'].value_counts()
        axes[0, 0].pie(risk_counts.values, labels=risk_counts.index, autopct='%1.1f%%')
        axes[0, 0].set_title('Customer Risk Distribution')
        
        # Churn probability distribution by segment
        for segment in ['High', 'Medium', 'Low']:
            segment_data = predictions_df[predictions_df['risk_segment'] == segment]['churn_probability']
            axes[0, 1].hist(segment_data, alpha=0.7, label=segment, bins=20)
        axes[0, 1].set_title('Churn Probability by Risk Segment')
        axes[0, 1].set_xlabel('Churn Probability')
        axes[0, 1].set_ylabel('Number of Customers')
        axes[0, 1].legend()
        
        # Risk vs customer count
        axes[1, 0].bar(risk_counts.index, risk_counts.values, color=['red', 'orange', 'green'])
        axes[1, 0].set_title('Number of Customers by Risk Level')
        axes[1, 0].set_ylabel('Number of Customers')
        
        # Risk percentage
        risk_percentages = (risk_counts / len(predictions_df)) * 100
        axes[1, 1].bar(risk_percentages.index, risk_percentages.values, color=['red', 'orange', 'green'])
        axes[1, 1].set_title('Percentage of Customers by Risk Level')
        axes[1, 1].set_ylabel('Percentage (%)')
        
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/risk_analysis.png", dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def create_feature_importance_charts(self, feature_importance_df):
        """Create feature importance visualizations"""
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Top 10 features
        top_features = feature_importance_df.head(10)
        axes[0, 0].barh(range(len(top_features)), top_features['importance'])
        axes[0, 0].set_yticks(range(len(top_features)))
        axes[0, 0].set_yticklabels(top_features['feature'])
        axes[0, 0].set_title('Top 10 Most Important Features')
        axes[0, 0].set_xlabel('Importance')
        
        # Feature importance distribution
        axes[0, 1].hist(feature_importance_df['importance'], bins=20, alpha=0.7)
        axes[0, 1].set_title('Feature Importance Distribution')
        axes[0, 1].set_xlabel('Importance')
        axes[0, 1].set_ylabel('Frequency')
        
        # Cumulative importance
        sorted_importance = feature_importance_df.sort_values('importance', ascending=False)
        cumulative_importance = sorted_importance['importance'].cumsum()
        axes[1, 0].plot(range(len(cumulative_importance)), cumulative_importance, marker='o')
        axes[1, 0].set_title('Cumulative Feature Importance')
        axes[1, 0].set_xlabel('Number of Features')
        axes[1, 0].set_ylabel('Cumulative Importance')
        
        # Feature categories
        feature_categories = {
            'Recency': ['days_since_last_purchase'],
            'Frequency': ['orders_last_30d', 'orders_last_90d', 'orders_last_180d'],
            'Monetary': ['revenue_last_30d', 'revenue_last_90d', 'avg_order_value_30d'],
            'Trend': ['pct_change_volume_30d_vs_90d', 'pct_change_revenue_30d_vs_90d'],
            'Profitability': ['avg_margin_per_kg_30d', 'total_profit_30d', 'avg_profit_per_order_30d']
        }
        
        category_importance = {}
        for category, features in feature_categories.items():
            category_features = feature_importance_df[feature_importance_df['feature'].isin(features)]
            category_importance[category] = category_features['importance'].sum()
        
        axes[1, 1].pie(category_importance.values(), labels=category_importance.keys(), autopct='%1.1f%%')
        axes[1, 1].set_title('Feature Importance by Category')
        
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/feature_importance.png", dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def create_business_impact_charts(self, predictions_df):
        """Create business impact analysis charts"""
        
        high_risk = predictions_df[predictions_df['risk_segment'] == 'High']
        
        # Extract business metrics
        total_costs = []
        total_revenues = []
        total_roi = []
        recommendation_types = []
        
        for _, customer in high_risk.iterrows():
            for rec in customer['recommendations']:
                total_costs.append(rec['estimated_cost_zar'])
                total_revenues.append(rec['expected_recovered_revenue_zar'])
                total_roi.append(rec['expected_recovered_revenue_zar'] - rec['estimated_cost_zar'])
                recommendation_types.append(rec['action'].split('.')[0][:30] + '...')
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Cost vs Revenue
        axes[0, 0].bar(['Total Cost', 'Expected Revenue'], 
                      [sum(total_costs), sum(total_revenues)], 
                      color=['red', 'green'])
        axes[0, 0].set_title('Total Retention Cost vs Expected Revenue')
        axes[0, 0].set_ylabel('Amount (ZAR)')
        
        # ROI Distribution
        axes[0, 1].hist(total_roi, bins=20, alpha=0.7, color='blue')
        axes[0, 1].set_title('ROI Distribution for Recommendations')
        axes[0, 1].set_xlabel('ROI (ZAR)')
        axes[0, 1].set_ylabel('Frequency')
        axes[0, 1].axvline(x=np.mean(total_roi), color='r', linestyle='--', 
                          label=f'Mean: ZAR {np.mean(total_roi):,.0f}')
        axes[0, 1].legend()
        
        # Cost breakdown by recommendation type
        if recommendation_types:
            unique_types = list(set(recommendation_types))
            type_costs = []
            for rec_type in unique_types:
                type_cost = sum([cost for i, cost in enumerate(total_costs) 
                               if recommendation_types[i] == rec_type])
                type_costs.append(type_cost)
            
            axes[1, 0].bar(range(len(unique_types)), type_costs)
            axes[1, 0].set_title('Cost Breakdown by Recommendation Type')
            axes[1, 0].set_ylabel('Cost (ZAR)')
            axes[1, 0].set_xticks(range(len(unique_types)))
            axes[1, 0].set_xticklabels(unique_types, rotation=45, ha='right')
        
        # ROI percentage
        roi_percentage = (sum(total_roi) / sum(total_costs)) * 100 if sum(total_costs) > 0 else 0
        axes[1, 1].pie([sum(total_costs), sum(total_roi)], 
                      labels=['Cost', 'ROI'], autopct='%1.1f%%')
        axes[1, 1].set_title(f'Cost vs ROI (ROI: {roi_percentage:.1f}%)')
        
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/business_impact.png", dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def create_customer_behavior_charts(self, data_df, predictions_df):
        """Create customer behavior analysis charts"""
        
        # Merge predictions with original data
        customer_behavior = data_df.groupby('Customer').agg({
            'Quantity_KG': ['count', 'sum', 'mean'],
            'Revenue': ['sum', 'mean'],
            'Net_Profit': ['sum', 'mean'],
            'Sale_Date': ['min', 'max']
        }).round(2)
        
        customer_behavior.columns = ['_'.join(col).strip() for col in customer_behavior.columns]
        customer_behavior['customer_tenure_days'] = (
            customer_behavior['Sale_Date_max'] - customer_behavior['Sale_Date_min']
        ).dt.days
        
        # Merge with predictions
        customer_behavior = customer_behavior.reset_index()
        customer_behavior = customer_behavior.merge(
            predictions_df[['customer_id', 'churn_probability', 'risk_segment']], 
            left_on='Customer', right_on='customer_id', how='left'
        )
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Customer tenure vs churn probability
        axes[0, 0].scatter(customer_behavior['customer_tenure_days'], 
                          customer_behavior['churn_probability'], alpha=0.7)
        axes[0, 0].set_title('Customer Tenure vs Churn Probability')
        axes[0, 0].set_xlabel('Customer Tenure (Days)')
        axes[0, 0].set_ylabel('Churn Probability')
        
        # Revenue vs churn probability
        axes[0, 1].scatter(customer_behavior['Revenue_sum'], 
                          customer_behavior['churn_probability'], alpha=0.7)
        axes[0, 1].set_title('Total Revenue vs Churn Probability')
        axes[0, 1].set_xlabel('Total Revenue (ZAR)')
        axes[0, 1].set_ylabel('Churn Probability')
        
        # Order frequency vs risk level
        risk_order_freq = customer_behavior.groupby('risk_segment')['Quantity_KG_count'].mean()
        axes[1, 0].bar(risk_order_freq.index, risk_order_freq.values, 
                      color=['red', 'orange', 'green'])
        axes[1, 0].set_title('Average Order Frequency by Risk Level')
        axes[1, 0].set_ylabel('Average Number of Orders')
        
        # Average order value vs risk level
        risk_avg_order = customer_behavior.groupby('risk_segment')['Revenue_mean'].mean()
        axes[1, 1].bar(risk_avg_order.index, risk_avg_order.values, 
                      color=['red', 'orange', 'green'])
        axes[1, 1].set_title('Average Order Value by Risk Level')
        axes[1, 1].set_ylabel('Average Order Value (ZAR)')
        
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/customer_behavior.png", dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def create_temporal_analysis_charts(self, data_df):
        """Create temporal analysis charts"""
        
        # Convert date column
        data_df['Sale_Date'] = pd.to_datetime(data_df['Sale_Date'])
        
        # Monthly trends
        monthly_data = data_df.groupby(data_df['Sale_Date'].dt.to_period('M')).agg({
            'Revenue': 'sum',
            'Quantity_KG': 'sum',
            'Customer': 'nunique'
        }).reset_index()
        monthly_data['Sale_Date'] = monthly_data['Sale_Date'].astype(str)
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Monthly revenue trend
        axes[0, 0].plot(range(len(monthly_data)), monthly_data['Revenue'], marker='o')
        axes[0, 0].set_title('Monthly Revenue Trend')
        axes[0, 0].set_xlabel('Month')
        axes[0, 0].set_ylabel('Revenue (ZAR)')
        axes[0, 0].tick_params(axis='x', rotation=45)
        
        # Monthly volume trend
        axes[0, 1].plot(range(len(monthly_data)), monthly_data['Quantity_KG'], marker='o', color='green')
        axes[0, 1].set_title('Monthly Volume Trend')
        axes[0, 1].set_xlabel('Month')
        axes[0, 1].set_ylabel('Volume (KG)')
        axes[0, 1].tick_params(axis='x', rotation=45)
        
        # Monthly customer count
        axes[1, 0].plot(range(len(monthly_data)), monthly_data['Customer'], marker='o', color='orange')
        axes[1, 0].set_title('Monthly Active Customers')
        axes[1, 0].set_xlabel('Month')
        axes[1, 0].set_ylabel('Number of Customers')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Revenue per customer
        monthly_data['revenue_per_customer'] = monthly_data['Revenue'] / monthly_data['Customer']
        axes[1, 1].plot(range(len(monthly_data)), monthly_data['revenue_per_customer'], marker='o', color='purple')
        axes[1, 1].set_title('Monthly Revenue per Customer')
        axes[1, 1].set_xlabel('Month')
        axes[1, 1].set_ylabel('Revenue per Customer (ZAR)')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(f"{self.output_dir}/temporal_analysis.png", dpi=300, bbox_inches='tight')
        plt.show()
        
        return fig
    
    def create_interactive_dashboard(self, predictions_df, training_results, data_df):
        """Create an interactive Plotly dashboard"""
        
        # Create interactive dashboard
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=(
                'Customer Risk Distribution', 'Churn Probability by Risk Level',
                'Top Customers by Risk', 'Revenue vs Churn Probability',
                'Feature Importance', 'Business Impact Summary'
            ),
            specs=[
                [{"type": "pie"}, {"type": "box"}],
                [{"type": "bar"}, {"type": "scatter"}],
                [{"type": "bar"}, {"type": "bar"}]
            ]
        )
        
        # 1. Risk Distribution
        risk_counts = predictions_df['risk_segment'].value_counts()
        fig.add_trace(
            go.Pie(labels=risk_counts.index, values=risk_counts.values, name="Risk Distribution"),
            row=1, col=1
        )
        
        # 2. Churn Probability by Risk Level
        for segment in ['High', 'Medium', 'Low']:
            segment_data = predictions_df[predictions_df['risk_segment'] == segment]['churn_probability']
            fig.add_trace(
                go.Box(y=segment_data, name=segment, boxpoints='all'),
                row=1, col=2
            )
        
        # 3. Top High-Risk Customers
        high_risk = predictions_df[predictions_df['risk_segment'] == 'High'].head(10)
        fig.add_trace(
            go.Bar(x=high_risk['customer_id'], y=high_risk['churn_probability'],
                   name="High Risk Customers"),
            row=2, col=1
        )
        
        # 4. Revenue vs Churn Probability (if available)
        if 'revenue_last_90d' in predictions_df.columns:
            fig.add_trace(
                go.Scatter(x=predictions_df['revenue_last_90d'], 
                          y=predictions_df['churn_probability'],
                          mode='markers', name="Revenue vs Churn"),
                row=2, col=2
            )
        
        # 5. Feature Importance
        if 'feature_importance' in training_results:
            feature_importance = pd.DataFrame(training_results['feature_importance'])
            top_features = feature_importance.head(10)
            fig.add_trace(
                go.Bar(x=top_features['importance'], y=top_features['feature'],
                       orientation='h', name="Feature Importance"),
                row=3, col=1
            )
        
        # 6. Business Impact Summary
        high_risk = predictions_df[predictions_df['risk_segment'] == 'High']
        total_cost = sum([sum([rec['estimated_cost_zar'] for rec in customer['recommendations']]) 
                         for _, customer in high_risk.iterrows()])
        total_revenue = sum([sum([rec['expected_recovered_revenue_zar'] for rec in customer['recommendations']]) 
                           for _, customer in high_risk.iterrows()])
        
        fig.add_trace(
            go.Bar(x=['Retention Cost', 'Expected Revenue', 'ROI'], 
                   y=[total_cost, total_revenue, total_revenue - total_cost],
                   name="Business Impact"),
            row=3, col=2
        )
        
        # Update layout
        fig.update_layout(
            height=1000, width=1200,
            title_text="Interactive Customer Churn Dashboard",
            showlegend=True
        )
        
        # Save interactive dashboard
        fig.write_html(f"{self.output_dir}/interactive_dashboard.html")
        
        return fig
    
    def generate_all_charts(self, predictions_df, training_results, data_df):
        """Generate all charts and save them"""
        
        print("📊 Generating comprehensive visualizations...")
        
        # Create feature importance DataFrame
        feature_importance_df = pd.DataFrame(training_results.get('feature_importance', []))
        
        # Create customer stats DataFrame
        data_df['Sale_Date'] = pd.to_datetime(data_df['Sale_Date'])
        customer_stats = data_df.groupby('Customer').agg({
            'Sale_Date': ['min', 'max'],
            'Revenue': 'sum',
            'Quantity_KG': 'sum'
        }).round(2)
        customer_stats.columns = ['_'.join(col).strip() for col in customer_stats.columns]
        customer_stats['customer_tenure_days'] = (
            customer_stats['Sale_Date_max'] - customer_stats['Sale_Date_min']
        ).dt.days
        
        # Generate all charts
        charts = {}
        
        print("  📈 Creating risk analysis charts...")
        charts['risk_analysis'] = self.create_risk_analysis_charts(predictions_df)
        
        print("  🔍 Creating feature importance charts...")
        if not feature_importance_df.empty:
            charts['feature_importance'] = self.create_feature_importance_charts(feature_importance_df)
        
        print("  💰 Creating business impact charts...")
        charts['business_impact'] = self.create_business_impact_charts(predictions_df)
        
        print("  👥 Creating customer behavior charts...")
        charts['customer_behavior'] = self.create_customer_behavior_charts(data_df, predictions_df)
        
        print("  📅 Creating temporal analysis charts...")
        charts['temporal_analysis'] = self.create_temporal_analysis_charts(data_df)
        
        print("  🎯 Creating comprehensive dashboard...")
        charts['dashboard'] = self.create_comprehensive_dashboard(
            predictions_df, training_results, data_df, feature_importance_df, customer_stats
        )
        
        print("  🌐 Creating interactive dashboard...")
        charts['interactive'] = self.create_interactive_dashboard(predictions_df, training_results, data_df)
        
        print(f"✅ All charts generated and saved to '{self.output_dir}/' directory")
        
        return charts

def create_visualization_report(predictions_df, training_results, data_df, output_dir='charts'):
    """Create a comprehensive visualization report"""
    
    visualizer = ChurnVisualizer(output_dir)
    charts = visualizer.generate_all_charts(predictions_df, training_results, data_df)
    
    # Create summary report
    report_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Customer Churn Prediction - Visualization Report</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
            .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
            .chart {{ text-align: center; margin: 20px 0; }}
            .summary {{ background-color: #e8f4f8; padding: 15px; border-radius: 5px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Customer Churn Prediction - Visualization Report</h1>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="summary">
            <h2>Executive Summary</h2>
            <ul>
                <li><strong>Total Customers Analyzed:</strong> {len(predictions_df)}</li>
                <li><strong>High-Risk Customers:</strong> {len(predictions_df[predictions_df['risk_segment'] == 'High'])}</li>
                <li><strong>Model Performance (AUC):</strong> {training_results.get('final_auc', 'N/A')}</li>
                <li><strong>Average Churn Probability:</strong> {predictions_df['churn_probability'].mean():.1%}</li>
            </ul>
        </div>
        
        <div class="section">
            <h2>Risk Analysis</h2>
            <div class="chart">
                <img src="risk_analysis.png" alt="Risk Analysis" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Feature Importance</h2>
            <div class="chart">
                <img src="feature_importance.png" alt="Feature Importance" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Business Impact Analysis</h2>
            <div class="chart">
                <img src="business_impact.png" alt="Business Impact" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Customer Behavior Analysis</h2>
            <div class="chart">
                <img src="customer_behavior.png" alt="Customer Behavior" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Temporal Analysis</h2>
            <div class="chart">
                <img src="temporal_analysis.png" alt="Temporal Analysis" style="max-width: 100%;">
            </div>
        </div>
        
        <div class="section">
            <h2>Interactive Dashboard</h2>
            <p><a href="interactive_dashboard.html" target="_blank">Open Interactive Dashboard</a></p>
            <p><a href="churn_dashboard.html" target="_blank">Open Comprehensive Dashboard</a></p>
        </div>
    </body>
    </html>
    """
    
    with open(f"{output_dir}/visualization_report.html", 'w') as f:
        f.write(report_html)
    
    print(f"📋 Visualization report created: {output_dir}/visualization_report.html")
    
    return charts
