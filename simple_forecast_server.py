#!/usr/bin/env python3
"""
Simple HTTP server for the enhanced forecasting API
"""
import os
import sys
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Add the backend directory to Python path
sys.path.append('/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend')

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
import django
django.setup()

from ml_models.services import EnhancedSalesForecastingService

class ForecastHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/v1/ml_models/sales-forecast/':
            try:
                # Read request body
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length)
                data = json.loads(post_data.decode('utf-8'))
                
                periods = data.get('periods', 12)
                include_analysis = data.get('include_analysis', True)
                
                # Generate forecast using our enhanced service
                service = EnhancedSalesForecastingService()
                result = service.forecast_sales_with_analysis(periods, None)
                
                if isinstance(result, tuple):
                    data, error = result
                    if error:
                        response = {'error': error}
                    else:
                        response = data
                else:
                    response = result
                
                # Send response
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
                self.send_header('Access-Control-Allow-Headers', 'Content-Type')
                self.end_headers()
                
                self.wfile.write(json.dumps(response).encode('utf-8'))
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        if self.path == '/api/v1/ml_models/':
            # Return mock ML models data
            response = {
                'models': [
                    {
                        'id': 1,
                        'name': 'Enhanced Sales Forecast',
                        'model_type': 'sales_forecast',
                        'is_active': True,
                        'created_at': '2025-01-01T00:00:00Z'
                    }
                ]
            }
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        elif self.path == '/api/v1/ml_models/predictions/':
            # Return mock predictions data
            response = {
                'predictions': [
                    {
                        'id': 1,
                        'model_type': 'sales_forecast',
                        'created_at': '2025-01-01T00:00:00Z'
                    }
                ]
            }
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress default logging
        pass

def run_server():
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, ForecastHandler)
    print(f"Enhanced Forecast Server running on http://localhost:8000")
    print("Press Ctrl+C to stop the server")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        httpd.shutdown()

if __name__ == '__main__':
    run_server()


