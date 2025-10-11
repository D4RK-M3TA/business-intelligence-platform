"""
Visualization Engine for Menilinks BI Platform
Generates charts, tables, and downloadable reports (PDF/CSV)
"""
import logging
import json
import csv
import io
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Union
from dataclasses import dataclass
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.conf import settings
try:
    # Use non-interactive backend to avoid Tk/Tcl issues on servers
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

try:
    import seaborn as sns
    SEABORN_AVAILABLE = True
except ImportError:
    SEABORN_AVAILABLE = False

try:
    import pandas as pd
    import numpy as np
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from io import BytesIO
import base64

logger = logging.getLogger(__name__)


@dataclass
class ChartConfig:
    """Chart configuration"""
    chart_type: str  # line, bar, pie, scatter, area
    title: str
    x_axis: str
    y_axis: str
    data: List[Dict[str, Any]]
    colors: Optional[List[str]] = None
    width: int = 800
    height: int = 400
    show_legend: bool = True
    show_grid: bool = True


@dataclass
class TableConfig:
    """Table configuration"""
    title: str
    headers: List[str]
    data: List[List[Any]]
    format_numbers: bool = True
    sortable: bool = True
    paginated: bool = False
    page_size: int = 50


@dataclass
class ReportConfig:
    """Report configuration"""
    title: str
    sections: List[Dict[str, Any]]
    format: str = 'pdf'  # pdf, html, csv
    include_charts: bool = True
    include_tables: bool = True
    include_summary: bool = True


class VisualizationEngine:
    """Engine for generating visualizations and reports"""
    
    def __init__(self):
        # Set up matplotlib style if available
        if MATPLOTLIB_AVAILABLE:
            try:
                plt.style.use('seaborn-v0_8')
            except:
                plt.style.use('default')
        
        if SEABORN_AVAILABLE:
            sns.set_palette("husl")
        
        # Define color schemes
        self.color_schemes = {
            'default': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd'],
            'business': ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#7209B7'],
            'mining': ['#8B4513', '#CD853F', '#DAA520', '#B8860B', '#D2691E']
        }
        
        # Chart type mappings
        self.chart_types = {
            'line': self._generate_line_chart,
            'bar': self._generate_bar_chart,
            'pie': self._generate_pie_chart,
            'scatter': self._generate_scatter_chart,
            'area': self._generate_area_chart,
            'histogram': self._generate_histogram
        }
    
    def generate_chart(self, config: ChartConfig) -> Dict[str, Any]:
        """Generate a chart based on configuration"""
        try:
            if config.chart_type not in self.chart_types:
                raise ValueError(f"Unsupported chart type: {config.chart_type}")
            
            chart_generator = self.chart_types[config.chart_type]
            chart_data = chart_generator(config)
            
            return {
                'success': True,
                'chart_type': config.chart_type,
                'title': config.title,
                'data': chart_data,
                'config': {
                    'width': config.width,
                    'height': config.height,
                    'show_legend': config.show_legend,
                    'show_grid': config.show_grid
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating chart: {e}")
            return {
                'success': False,
                'error': str(e),
                'chart_type': config.chart_type,
                'title': config.title
            }
    
    def generate_table(self, config: TableConfig) -> Dict[str, Any]:
        """Generate a table based on configuration"""
        try:
            # Format numbers if requested
            formatted_data = config.data
            if config.format_numbers:
                formatted_data = self._format_table_numbers(formatted_data)
            
            # Apply pagination if requested
            if config.paginated and len(formatted_data) > config.page_size:
                formatted_data = formatted_data[:config.page_size]
            
            return {
                'success': True,
                'title': config.title,
                'headers': config.headers,
                'data': formatted_data,
                'total_rows': len(config.data),
                'displayed_rows': len(formatted_data),
                'config': {
                    'sortable': config.sortable,
                    'paginated': config.paginated,
                    'page_size': config.page_size
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating table: {e}")
            return {
                'success': False,
                'error': str(e),
                'title': config.title
            }
    
    def generate_report(self, config: ReportConfig) -> Dict[str, Any]:
        """Generate a comprehensive report"""
        try:
            report_data = {
                'title': config.title,
                'generated_at': datetime.now().isoformat(),
                'sections': []
            }
            
            for section in config.sections:
                section_data = self._process_report_section(section, config)
                report_data['sections'].append(section_data)
            
            # Generate the report in the requested format
            if config.format == 'pdf':
                report_content = self._generate_pdf_report(report_data)
            elif config.format == 'html':
                report_content = self._generate_html_report(report_data)
            elif config.format == 'csv':
                report_content = self._generate_csv_report(report_data)
            else:
                raise ValueError(f"Unsupported report format: {config.format}")
            
            return {
                'success': True,
                'format': config.format,
                'title': config.title,
                'content': report_content,
                'sections_count': len(report_data['sections']),
                'generated_at': report_data['generated_at']
            }
            
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            return {
                'success': False,
                'error': str(e),
                'format': config.format,
                'title': config.title
            }
    
    def _generate_line_chart(self, config: ChartConfig) -> Dict[str, Any]:
        """Generate line chart data"""
        if not MATPLOTLIB_AVAILABLE:
            return {
                'success': False,
                'error': 'Matplotlib not available for chart generation'
            }
        
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        # Prepare data
        x_data = []
        y_data = []
        
        for item in config.data:
            x_data.append(item.get(config.x_axis))
            y_data.append(item.get(config.y_axis))
        # Coerce axes to correct types to avoid categorical warnings
        x_data = self._coerce_axis_data(x_data, prefer_datetime=True)
        y_data = self._coerce_axis_data(y_data, prefer_numeric=True)
        
        # Create line plot
        ax.plot(x_data, y_data, marker='o', linewidth=2, markersize=6)
        
        # Customize chart
        ax.set_title(config.title, fontsize=14, fontweight='bold')
        ax.set_xlabel(config.x_axis, fontsize=12)
        ax.set_ylabel(config.y_axis, fontsize=12)
        
        if config.show_grid:
            ax.grid(True, alpha=0.3)
        
        # Format x-axis for dates if applicable
        if self._is_date_data(x_data):
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
            ax.xaxis.set_major_locator(mdates.MonthLocator())
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        plt.tight_layout()
        
        # Convert to base64
        chart_base64 = self._fig_to_base64(fig)
        plt.close(fig)
        
        return {
            'type': 'line',
            'data': {
                'x': x_data,
                'y': y_data
            },
            'image': chart_base64
        }
    
    def _generate_bar_chart(self, config: ChartConfig) -> Dict[str, Any]:
        """Generate bar chart data"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        # Prepare data
        x_data = []
        y_data = []
        
        for item in config.data:
            x_data.append(item.get(config.x_axis))
            y_data.append(item.get(config.y_axis))
        # Keep x categorical, but ensure y is numeric
        y_data = self._coerce_axis_data(y_data, prefer_numeric=True)
        
        # Create bar plot
        bars = ax.bar(x_data, y_data, color=self.color_schemes['business'])
        
        # Customize chart
        ax.set_title(config.title, fontsize=14, fontweight='bold')
        ax.set_xlabel(config.x_axis, fontsize=12)
        ax.set_ylabel(config.y_axis, fontsize=12)
        
        if config.show_grid:
            ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:,.0f}', ha='center', va='bottom')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Convert to base64
        chart_base64 = self._fig_to_base64(fig)
        plt.close(fig)
        
        return {
            'type': 'bar',
            'data': {
                'x': x_data,
                'y': y_data
            },
            'image': chart_base64
        }
    
    def _generate_pie_chart(self, config: ChartConfig) -> Dict[str, Any]:
        """Generate pie chart data"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        # Prepare data
        labels = []
        values = []
        
        for item in config.data:
            labels.append(item.get(config.x_axis))
            values.append(item.get(config.y_axis))
        
        # Create pie chart
        colors = config.colors or self.color_schemes['business']
        wedges, texts, autotexts = ax.pie(values, labels=labels, autopct='%1.1f%%',
                                         colors=colors, startangle=90)
        
        # Customize chart
        ax.set_title(config.title, fontsize=14, fontweight='bold')
        
        # Improve text readability
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        
        # Convert to base64
        chart_base64 = self._fig_to_base64(fig)
        plt.close(fig)
        
        return {
            'type': 'pie',
            'data': {
                'labels': labels,
                'values': values
            },
            'image': chart_base64
        }
    
    def _generate_scatter_chart(self, config: ChartConfig) -> Dict[str, Any]:
        """Generate scatter chart data"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        # Prepare data
        x_data = []
        y_data = []
        
        for item in config.data:
            x_data.append(item.get(config.x_axis))
            y_data.append(item.get(config.y_axis))
        x_data = self._coerce_axis_data(x_data, prefer_datetime=True)
        y_data = self._coerce_axis_data(y_data, prefer_numeric=True)
        
        # Create scatter plot
        ax.scatter(x_data, y_data, alpha=0.7, s=60, color=self.color_schemes['business'][0])
        
        # Customize chart
        ax.set_title(config.title, fontsize=14, fontweight='bold')
        ax.set_xlabel(config.x_axis, fontsize=12)
        ax.set_ylabel(config.y_axis, fontsize=12)
        
        if config.show_grid:
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Convert to base64
        chart_base64 = self._fig_to_base64(fig)
        plt.close(fig)
        
        return {
            'type': 'scatter',
            'data': {
                'x': x_data,
                'y': y_data
            },
            'image': chart_base64
        }
    
    def _generate_area_chart(self, config: ChartConfig) -> Dict[str, Any]:
        """Generate area chart data"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        # Prepare data
        x_data = []
        y_data = []
        
        for item in config.data:
            x_data.append(item.get(config.x_axis))
            y_data.append(item.get(config.y_axis))
        x_data = self._coerce_axis_data(x_data, prefer_datetime=True)
        y_data = self._coerce_axis_data(y_data, prefer_numeric=True)
        
        # Create area plot
        ax.fill_between(x_data, y_data, alpha=0.7, color=self.color_schemes['business'][0])
        ax.plot(x_data, y_data, color=self.color_schemes['business'][1], linewidth=2)
        
        # Customize chart
        ax.set_title(config.title, fontsize=14, fontweight='bold')
        ax.set_xlabel(config.x_axis, fontsize=12)
        ax.set_ylabel(config.y_axis, fontsize=12)
        
        if config.show_grid:
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Convert to base64
        chart_base64 = self._fig_to_base64(fig)
        plt.close(fig)
        
        return {
            'type': 'area',
            'data': {
                'x': x_data,
                'y': y_data
            },
            'image': chart_base64
        }
    
    def _generate_histogram(self, config: ChartConfig) -> Dict[str, Any]:
        """Generate histogram data"""
        fig, ax = plt.subplots(figsize=(config.width/100, config.height/100))
        
        # Prepare data
        values = []
        for item in config.data:
            values.append(item.get(config.y_axis))
        
        # Create histogram
        ax.hist(values, bins=20, alpha=0.7, color=self.color_schemes['business'][0],
                edgecolor='black')
        
        # Customize chart
        ax.set_title(config.title, fontsize=14, fontweight='bold')
        ax.set_xlabel(config.y_axis, fontsize=12)
        ax.set_ylabel('Frequency', fontsize=12)
        
        if config.show_grid:
            ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        # Convert to base64
        chart_base64 = self._fig_to_base64(fig)
        plt.close(fig)
        
        return {
            'type': 'histogram',
            'data': {
                'values': values
            },
            'image': chart_base64
        }
    
    def _format_table_numbers(self, data: List[List[Any]]) -> List[List[Any]]:
        """Format numbers in table data"""
        formatted_data = []
        
        for row in data:
            formatted_row = []
            for cell in row:
                if isinstance(cell, (int, float)):
                    if isinstance(cell, float):
                        formatted_row.append(f"{cell:,.2f}")
                    else:
                        formatted_row.append(f"{cell:,}")
                else:
                    formatted_row.append(cell)
            formatted_data.append(formatted_row)
        
        return formatted_data
    
    def _process_report_section(self, section: Dict[str, Any], config: ReportConfig) -> Dict[str, Any]:
        """Process a report section"""
        section_type = section.get('type', 'text')
        section_data = {
            'type': section_type,
            'title': section.get('title', ''),
            'content': section.get('content', '')
        }
        
        if section_type == 'chart' and config.include_charts:
            chart_config = ChartConfig(**section.get('chart_config', {}))
            chart_result = self.generate_chart(chart_config)
            section_data['chart'] = chart_result
        
        elif section_type == 'table' and config.include_tables:
            table_config = TableConfig(**section.get('table_config', {}))
            table_result = self.generate_table(table_config)
            section_data['table'] = table_result
        
        elif section_type == 'kpi' and config.include_summary:
            section_data['kpi'] = section.get('kpi_data', {})
        
        return section_data
    
    def _generate_pdf_report(self, report_data: Dict[str, Any]) -> str:
        """Generate PDF report (placeholder - would use reportlab or similar)"""
        # This is a simplified implementation
        # In practice, you'd use reportlab or weasyprint for PDF generation
        
        html_content = self._generate_html_report(report_data)
        
        # For now, return the HTML content as base64
        # In production, you'd convert HTML to PDF
        return base64.b64encode(html_content.encode()).decode()
    
    def _generate_html_report(self, report_data: Dict[str, Any]) -> str:
        """Generate HTML report"""
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>{title}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .section {{ margin-bottom: 30px; page-break-inside: avoid; }}
                .section-title {{ font-size: 18px; font-weight: bold; margin-bottom: 15px; }}
                .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; }}
                .kpi-card {{ border: 1px solid #ddd; padding: 15px; text-align: center; }}
                .kpi-value {{ font-size: 24px; font-weight: bold; color: #2E86AB; }}
                .kpi-label {{ font-size: 14px; color: #666; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .chart {{ text-align: center; margin: 20px 0; }}
                .footer {{ margin-top: 50px; text-align: center; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{title}</h1>
                <p>Generated on {generated_at}</p>
            </div>
            
            {sections_html}
            
            <div class="footer">
                <p>Report generated by Menilinks BI Platform</p>
            </div>
        </body>
        </html>
        """
        
        sections_html = ""
        for section in report_data['sections']:
            sections_html += self._render_section_html(section)
        
        return html_template.format(
            title=report_data['title'],
            generated_at=report_data['generated_at'],
            sections_html=sections_html
        )
    
    def _render_section_html(self, section: Dict[str, Any]) -> str:
        """Render a section as HTML"""
        section_type = section.get('type', 'text')
        
        if section_type == 'kpi':
            return self._render_kpi_section_html(section)
        elif section_type == 'chart':
            return self._render_chart_section_html(section)
        elif section_type == 'table':
            return self._render_table_section_html(section)
        else:
            return f"""
            <div class="section">
                <div class="section-title">{section.get('title', '')}</div>
                <div>{section.get('content', '')}</div>
            </div>
            """
    
    def _render_kpi_section_html(self, section: Dict[str, Any]) -> str:
        """Render KPI section as HTML"""
        kpi_data = section.get('kpi', {})
        
        html = f"""
        <div class="section">
            <div class="section-title">{section.get('title', 'KPIs')}</div>
            <div class="kpi-grid">
        """
        
        for kpi_name, kpi_value in kpi_data.items():
            html += f"""
                <div class="kpi-card">
                    <div class="kpi-value">{kpi_value:,.2f}</div>
                    <div class="kpi-label">{kpi_name.replace('_', ' ').title()}</div>
                </div>
            """
        
        html += """
            </div>
        </div>
        """
        
        return html
    
    def _render_chart_section_html(self, section: Dict[str, Any]) -> str:
        """Render chart section as HTML"""
        chart = section.get('chart', {})
        
        if chart.get('success'):
            return f"""
            <div class="section">
                <div class="section-title">{section.get('title', 'Chart')}</div>
                <div class="chart">
                    <img src="data:image/png;base64,{chart['data']['image']}" 
                         alt="{chart['title']}" style="max-width: 100%; height: auto;">
                </div>
            </div>
            """
        else:
            return f"""
            <div class="section">
                <div class="section-title">{section.get('title', 'Chart')}</div>
                <div>Error generating chart: {chart.get('error', 'Unknown error')}</div>
            </div>
            """
    
    def _render_table_section_html(self, section: Dict[str, Any]) -> str:
        """Render table section as HTML"""
        table = section.get('table', {})
        
        if table.get('success'):
            headers = table.get('headers', [])
            data = table.get('data', [])
            
            html = f"""
            <div class="section">
                <div class="section-title">{section.get('title', 'Table')}</div>
                <table>
                    <thead>
                        <tr>
            """
            
            for header in headers:
                html += f"<th>{header}</th>"
            
            html += """
                        </tr>
                    </thead>
                    <tbody>
            """
            
            for row in data:
                html += "<tr>"
                for cell in row:
                    html += f"<td>{cell}</td>"
                html += "</tr>"
            
            html += """
                    </tbody>
                </table>
            </div>
            """
            
            return html
        else:
            return f"""
            <div class="section">
                <div class="section-title">{section.get('title', 'Table')}</div>
                <div>Error generating table: {table.get('error', 'Unknown error')}</div>
            </div>
            """
    
    def _generate_csv_report(self, report_data: Dict[str, Any]) -> str:
        """Generate CSV report"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([report_data['title']])
        writer.writerow(['Generated on', report_data['generated_at']])
        writer.writerow([])
        
        # Write sections
        for section in report_data['sections']:
            writer.writerow([section.get('title', '')])
            
            if section.get('type') == 'table' and section.get('table', {}).get('success'):
                table = section['table']
                writer.writerow(table.get('headers', []))
                writer.writerows(table.get('data', []))
            
            elif section.get('type') == 'kpi':
                kpi_data = section.get('kpi', {})
                for kpi_name, kpi_value in kpi_data.items():
                    writer.writerow([kpi_name, kpi_value])
            
            writer.writerow([])
        
        return output.getvalue()
    
    def _fig_to_base64(self, fig) -> str:
        """Convert matplotlib figure to base64 string"""
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.getvalue()).decode()
        buffer.close()
        return image_base64
    
    def _is_date_data(self, data: List[Any]) -> bool:
        """Check if data contains dates"""
        if not data:
            return False
        
        # Check if first few items are dates
        for item in data[:3]:
            if not isinstance(item, (datetime, str)):
                return False
            if isinstance(item, str):
                try:
                    datetime.fromisoformat(item)
                except ValueError:
                    return False
        
        return True

    def _coerce_axis_data(self, data: List[Any], prefer_datetime: bool = False, prefer_numeric: bool = False) -> List[Any]:
        """Convert axis data to appropriate types to avoid Matplotlib categorical warnings.
        - If prefer_datetime, try to parse ISO date strings to datetime objects.
        - If prefer_numeric, try to cast numeric-like strings to floats.
        Fallback to original values if parsing fails.
        """
        if not data:
            return data
        
        # Attempt datetime first when requested
        if prefer_datetime:
            parsed = []
            all_parsed = True
            for v in data:
                try:
                    if isinstance(v, str):
                        parsed.append(datetime.fromisoformat(v))
                    else:
                        parsed.append(v)
                except Exception:
                    all_parsed = False
                    break
            
            if all_parsed and len(parsed) == len(data):
                return parsed
        
        # Attempt numeric conversion if requested
        if prefer_numeric:
            parsed = []
            for v in data:
                try:
                    # Convert string numbers to float
                    if isinstance(v, str):
                        parsed.append(float(v))
                    elif isinstance(v, (int, float)):
                        parsed.append(float(v))
                    else:
                        # If it's not convertible, keep original
                        parsed.append(v)
                except (ValueError, TypeError):
                    # If conversion fails, keep original value
                    parsed.append(v)
            return parsed
        
        return data
