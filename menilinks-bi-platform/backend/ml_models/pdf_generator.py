"""
PDF Report Generator with Visualizations
Generates comprehensive PDF reports with charts for sales forecasting
"""

import os
import io
import base64
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import tempfile

# Set plotting style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class SalesForecastPDFGenerator:
    """Generate PDF reports with visualizations for sales forecasting"""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
        
    def generate_forecast_pdf(self, forecast_data, analysis_data=None, output_path=None):
        """Generate comprehensive PDF report with visualizations"""
        
        if output_path is None:
            output_path = os.path.join(self.temp_dir, f"sales_forecast_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
        
        # Create PDF document
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        story.append(Paragraph("Sales Forecast Report", title_style))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Summary section
        if forecast_data and 'forecast' in forecast_data:
            summary_data = self._calculate_summary(forecast_data['forecast'])
            story.append(Paragraph("Executive Summary", styles['Heading2']))
            story.append(self._create_summary_table(summary_data))
            story.append(Spacer(1, 20))
            
            # Generate and add visualizations
            charts = self._generate_charts(forecast_data, analysis_data)
            
            for chart_title, chart_path in charts.items():
                if os.path.exists(chart_path):
                    story.append(Paragraph(chart_title, styles['Heading2']))
                    story.append(Spacer(1, 10))
                    
                    # Add chart image
                    img = Image(chart_path, width=6*inch, height=4*inch)
                    story.append(img)
                    story.append(Spacer(1, 20))
            
            # Detailed forecast table
            story.append(Paragraph("Detailed Forecast", styles['Heading2']))
            story.append(self._create_forecast_table(forecast_data['forecast']))
        
        # Build PDF
        doc.build(story)
        return output_path
    
    def _calculate_summary(self, forecast_data):
        """Calculate summary statistics from forecast data"""
        if not forecast_data:
            return {}
        
        total_revenue = sum(item.get('revenue_forecast', 0) for item in forecast_data)
        total_profit = sum(item.get('profit_forecast', 0) for item in forecast_data)
        total_expenses = sum(item.get('total_expense_forecast', 0) for item in forecast_data)
        
        avg_revenue = total_revenue / len(forecast_data) if forecast_data else 0
        avg_profit = total_profit / len(forecast_data) if forecast_data else 0
        
        return {
            'total_revenue': total_revenue,
            'total_profit': total_profit,
            'total_expenses': total_expenses,
            'avg_revenue': avg_revenue,
            'avg_profit': avg_profit,
            'periods': len(forecast_data)
        }
    
    def _create_summary_table(self, summary_data):
        """Create summary statistics table"""
        data = [
            ['Metric', 'Value'],
            ['Total Revenue Forecast', f"R{summary_data.get('total_revenue', 0):,.2f}"],
            ['Total Profit Forecast', f"R{summary_data.get('total_profit', 0):,.2f}"],
            ['Total Expenses Forecast', f"R{summary_data.get('total_expenses', 0):,.2f}"],
            ['Average Monthly Revenue', f"R{summary_data.get('avg_revenue', 0):,.2f}"],
            ['Average Monthly Profit', f"R{summary_data.get('avg_profit', 0):,.2f}"],
            ['Forecast Periods', f"{summary_data.get('periods', 0)} months"]
        ]
        
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        return table
    
    def _create_forecast_table(self, forecast_data):
        """Create detailed forecast table"""
        if not forecast_data:
            return Paragraph("No forecast data available", getSampleStyleSheet()['Normal'])
        
        # Limit to first 12 months for readability
        limited_data = forecast_data[:12]
        
        data = [['Date', 'Revenue (ZAR)', 'Profit (ZAR)', 'Total Expenses (ZAR)', 'Confidence (%)']]
        
        for item in limited_data:
            data.append([
                item.get('date', '')[:7],  # YYYY-MM format
                f"R{item.get('revenue_forecast', 0):,.0f}",
                f"R{item.get('profit_forecast', 0):,.0f}",
                f"R{item.get('total_expense_forecast', 0):,.0f}",
                f"{item.get('confidence', 0) * 100:.1f}%"
            ])
        
        table = Table(data, colWidths=[1*inch, 1.5*inch, 1.5*inch, 1.5*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8)
        ]))
        
        return table
    
    def _generate_charts(self, forecast_data, analysis_data=None):
        """Generate all visualization charts"""
        charts = {}
        
        if not forecast_data or 'forecast' not in forecast_data:
            return charts
        
        forecast_list = forecast_data['forecast']
        
        # 1. Revenue Forecast Chart
        charts['Revenue Forecast Trend'] = self._create_revenue_chart(forecast_list)
        
        # 2. Profit vs Expenses Chart
        charts['Profit vs Expenses Analysis'] = self._create_profit_expenses_chart(forecast_list)
        
        # 3. Expense Breakdown Chart
        charts['Expense Breakdown'] = self._create_expense_breakdown_chart(forecast_list)
        
        # 4. Confidence Analysis Chart
        charts['Forecast Confidence Analysis'] = self._create_confidence_chart(forecast_list)
        
        return charts
    
    def _create_revenue_chart(self, forecast_data):
        """Create revenue forecast line chart"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        dates = [item.get('date', '')[:7] for item in forecast_data]
        revenue = [item.get('revenue_forecast', 0) for item in forecast_data]
        profit = [item.get('profit_forecast', 0) for item in forecast_data]
        
        ax.plot(dates, revenue, marker='o', linewidth=2, label='Revenue Forecast', color='#2E8B57')
        ax.plot(dates, profit, marker='s', linewidth=2, label='Profit Forecast', color='#FF6347')
        
        ax.set_title('Revenue and Profit Forecast', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Amount (ZAR)', fontsize=12)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Rotate x-axis labels for better readability
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        chart_path = os.path.join(self.temp_dir, 'revenue_chart.png')
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return chart_path
    
    def _create_profit_expenses_chart(self, forecast_data):
        """Create profit vs expenses comparison chart"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        dates = [item.get('date', '')[:7] for item in forecast_data]
        profit = [item.get('profit_forecast', 0) for item in forecast_data]
        expenses = [item.get('total_expense_forecast', 0) for item in forecast_data]
        
        x = np.arange(len(dates))
        width = 0.35
        
        ax.bar(x - width/2, profit, width, label='Profit Forecast', color='#32CD32', alpha=0.8)
        ax.bar(x + width/2, expenses, width, label='Total Expenses', color='#FF4500', alpha=0.8)
        
        ax.set_title('Profit vs Expenses Comparison', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Amount (ZAR)', fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(dates, rotation=45)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        chart_path = os.path.join(self.temp_dir, 'profit_expenses_chart.png')
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return chart_path
    
    def _create_expense_breakdown_chart(self, forecast_data):
        """Create expense breakdown pie chart"""
        if not forecast_data:
            return None
        
        # Calculate total expenses by category
        expense_totals = {
            'Labor': 0,
            'Utilities': 0,
            'Maintenance': 0,
            'Chemicals': 0,
            'Admin': 0
        }
        
        for item in forecast_data:
            expense_forecasts = item.get('expense_forecasts', {})
            expense_totals['Labor'] += expense_forecasts.get('labor_expense', 0)
            expense_totals['Utilities'] += expense_forecasts.get('utilities_expense', 0)
            expense_totals['Maintenance'] += expense_forecasts.get('maintenance_expense', 0)
            expense_totals['Chemicals'] += expense_forecasts.get('chemicals_expense', 0)
            expense_totals['Admin'] += expense_forecasts.get('admin_expense', 0)
        
        # Filter out zero values
        expense_totals = {k: v for k, v in expense_totals.items() if v > 0}
        
        if not expense_totals:
            return None
        
        fig, ax = plt.subplots(figsize=(8, 8))
        
        labels = list(expense_totals.keys())
        sizes = list(expense_totals.values())
        colors = ['#FF9999', '#66B3FF', '#99FF99', '#FFCC99', '#FF99CC']
        
        ax.pie(sizes, labels=labels, colors=colors[:len(labels)], autopct='%1.1f%%', startangle=90)
        ax.set_title('Expense Breakdown by Category', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        chart_path = os.path.join(self.temp_dir, 'expense_breakdown_chart.png')
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return chart_path
    
    def _create_confidence_chart(self, forecast_data):
        """Create forecast confidence analysis chart"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        dates = [item.get('date', '')[:7] for item in forecast_data]
        confidence = [item.get('confidence', 0) * 100 for item in forecast_data]
        
        bars = ax.bar(dates, confidence, color='#4CAF50', alpha=0.7)
        
        # Add confidence level annotations
        for bar, conf in zip(bars, confidence):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                   f'{conf:.1f}%', ha='center', va='bottom', fontsize=9)
        
        ax.set_title('Forecast Confidence Analysis', fontsize=14, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Confidence Level (%)', fontsize=12)
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        chart_path = os.path.join(self.temp_dir, 'confidence_chart.png')
        plt.savefig(chart_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        return chart_path
    
    def cleanup(self):
        """Clean up temporary files"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)













































