#!/usr/bin/env python3
"""
Simple API test to check if the endpoint is working
"""

import requests
import json

def test_api():
    url = "http://localhost:8000/api/v1/ml/project-prediction/"
    payload = {
        "projectType": "Loading",
        "loadCount": 10,
        "materialStatus": "Crushed",
        "startDate": "2024-01-01"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"predictedEndDate: {data.get('predictedEndDate', 'NOT FOUND')}")
            print(f"predictedDuration: {data.get('predictedDuration', 'NOT FOUND')}")
        else:
            print(f"Error: {response.status_code}")
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    test_api()







