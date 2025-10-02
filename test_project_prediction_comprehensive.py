#!/usr/bin/env python3
"""
Comprehensive test script for project prediction model
Tests all possible scenarios and identifies inconsistencies
"""

import os
import sys
import json
import requests
from datetime import datetime, timedelta
import pandas as pd

# Add the backend path to import Django models
sys.path.append('/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend')

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
import django
django.setup()

from ml_models.prediction_service import ProjectPredictionService

class ProjectPredictionTester:
    def __init__(self):
        self.base_url = "http://localhost:8000/api/v1/ml/project-prediction/"
        self.results = []
        self.inconsistencies = []
        
        # Test scenarios covering all possible combinations
        self.task_types = ['Loading', 'Transport', 'Washing', 'Weighing', 'Crushing', 'Quality Testing']
        self.material_statuses = ['Crushed', 'Uncrushed', 'Tailings']
        self.load_counts = [1, 5, 10, 15, 20, 25, 50, 100, 200, 500]
        self.start_dates = [
            datetime.now().strftime('%Y-%m-%d'),
            (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
            (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        ]
    
    def test_direct_service(self):
        """Test the prediction service directly"""
        print("Testing direct prediction service...")
        service = ProjectPredictionService()
        
        for task_type in self.task_types:
            for material_status in self.material_statuses:
                for load_count in self.load_counts:
                    try:
                        start_date = datetime.now()
                        duration, cost = service.predict_project(task_type, load_count, material_status, start_date)
                        
                        result = {
                            'method': 'direct_service',
                            'task_type': task_type,
                            'material_status': material_status,
                            'load_count': load_count,
                            'duration': duration,
                            'cost': cost,
                            'timestamp': datetime.now().isoformat()
                        }
                        self.results.append(result)
                        
                        print(f"✓ {task_type} | {material_status} | {load_count} loads → {duration:.1f} days, R{cost:,.0f}")
                        
                    except Exception as e:
                        print(f"✗ Error testing {task_type} | {material_status} | {load_count}: {e}")
                        self.inconsistencies.append({
                            'type': 'direct_service_error',
                            'scenario': f"{task_type}|{material_status}|{load_count}",
                            'error': str(e)
                        })
    
    def test_api_endpoint(self):
        """Test the API endpoint"""
        print("\nTesting API endpoint...")
        
        for task_type in self.task_types:
            for material_status in self.material_statuses:
                for load_count in [1, 10, 50, 100]:  # Reduced set for API testing
                    for start_date in self.start_dates:
                        try:
                            payload = {
                                'projectType': task_type,
                                'loadCount': load_count,
                                'materialStatus': material_status,
                                'startDate': start_date
                            }
                            
                            response = requests.post(self.base_url, json=payload, timeout=10)
                            
                            if response.status_code == 200:
                                data = response.json()
                                result = {
                                    'method': 'api_endpoint',
                                    'task_type': task_type,
                                    'material_status': material_status,
                                    'load_count': load_count,
                                    'start_date': start_date,
                                    'predicted_duration': data.get('predictedDuration'),
                                    'predicted_end_date': data.get('predictedEndDate'),
                                    'predicted_cost': data.get('predictedCost'),
                                    'duration_confidence': data.get('durationConfidence'),
                                    'cost_confidence': data.get('costConfidence'),
                                    'success_probability': data.get('successProbability'),
                                    'timestamp': datetime.now().isoformat()
                                }
                                self.results.append(result)
                                
                                print(f"✓ API: {task_type} | {material_status} | {load_count} loads → {data.get('predictedDuration')} days")
                                
                            else:
                                print(f"✗ API Error: {response.status_code} - {response.text}")
                                self.inconsistencies.append({
                                    'type': 'api_error',
                                    'scenario': f"{task_type}|{material_status}|{load_count}",
                                    'status_code': response.status_code,
                                    'response': response.text
                                })
                                
                        except Exception as e:
                            print(f"✗ API Exception: {task_type} | {material_status} | {load_count}: {e}")
                            self.inconsistencies.append({
                                'type': 'api_exception',
                                'scenario': f"{task_type}|{material_status}|{load_count}",
                                'error': str(e)
                            })
    
    def analyze_duration_scaling(self):
        """Analyze if duration scales properly with load count"""
        print("\nAnalyzing duration scaling...")
        
        # Group results by task type and material status
        df = pd.DataFrame(self.results)
        
        for task_type in self.task_types:
            for material_status in self.material_statuses:
                subset = df[
                    (df['task_type'] == task_type) & 
                    (df['material_status'] == material_status) &
                    (df['method'] == 'direct_service')
                ].sort_values('load_count')
                
                if len(subset) < 2:
                    continue
                
                # Check if duration increases with load count
                durations = subset['duration'].values
                load_counts = subset['load_count'].values
                
                # Calculate correlation
                correlation = pd.Series(durations).corr(pd.Series(load_counts))
                
                if correlation < 0.5:  # Weak positive correlation
                    self.inconsistencies.append({
                        'type': 'duration_scaling_issue',
                        'scenario': f"{task_type}|{material_status}",
                        'correlation': correlation,
                        'durations': durations.tolist(),
                        'load_counts': load_counts.tolist()
                    })
                    print(f"⚠️  Weak duration scaling: {task_type} | {material_status} (correlation: {correlation:.3f})")
                
                # Check for duplicate durations
                unique_durations = len(set(durations))
                if unique_durations < len(durations) * 0.5:  # Less than 50% unique durations
                    self.inconsistencies.append({
                        'type': 'duplicate_durations',
                        'scenario': f"{task_type}|{material_status}",
                        'unique_durations': unique_durations,
                        'total_scenarios': len(durations),
                        'durations': durations.tolist()
                    })
                    print(f"⚠️  Many duplicate durations: {task_type} | {material_status} ({unique_durations}/{len(durations)} unique)")
    
    def analyze_cost_consistency(self):
        """Analyze cost consistency"""
        print("\nAnalyzing cost consistency...")
        
        df = pd.DataFrame(self.results)
        
        for task_type in self.task_types:
            for material_status in self.material_statuses:
                subset = df[
                    (df['task_type'] == task_type) & 
                    (df['material_status'] == material_status) &
                    (df['method'] == 'direct_service')
                ].sort_values('load_count')
                
                if len(subset) < 2:
                    continue
                
                # Check if cost increases with load count
                costs = subset['cost'].values
                load_counts = subset['load_count'].values
                
                correlation = pd.Series(costs).corr(pd.Series(load_counts))
                
                if correlation < 0.7:  # Should have strong positive correlation
                    self.inconsistencies.append({
                        'type': 'cost_scaling_issue',
                        'scenario': f"{task_type}|{material_status}",
                        'correlation': correlation,
                        'costs': costs.tolist(),
                        'load_counts': load_counts.tolist()
                    })
                    print(f"⚠️  Weak cost scaling: {task_type} | {material_status} (correlation: {correlation:.3f})")
                
                # Check for unrealistic costs
                cost_per_load = costs / load_counts
                if any(cost_per_load < 1000) or any(cost_per_load > 50000):
                    self.inconsistencies.append({
                        'type': 'unrealistic_costs',
                        'scenario': f"{task_type}|{material_status}",
                        'cost_per_load': cost_per_load.tolist(),
                        'load_counts': load_counts.tolist()
                    })
                    print(f"⚠️  Unrealistic cost per load: {task_type} | {material_status}")
    
    def analyze_end_date_consistency(self):
        """Analyze end date calculation consistency"""
        print("\nAnalyzing end date consistency...")
        
        api_results = [r for r in self.results if r['method'] == 'api_endpoint']
        
        for result in api_results:
            try:
                start_date = datetime.strptime(result['start_date'], '%Y-%m-%d')
                predicted_end_date = datetime.strptime(result['predicted_end_date'], '%Y-%m-%d')
                predicted_duration = result['predicted_duration']
                
                # Calculate expected end date
                expected_end_date = start_date + timedelta(days=predicted_duration)
                
                if predicted_end_date != expected_end_date:
                    self.inconsistencies.append({
                        'type': 'end_date_mismatch',
                        'scenario': f"{result['task_type']}|{result['material_status']}|{result['load_count']}",
                        'start_date': result['start_date'],
                        'predicted_duration': predicted_duration,
                        'predicted_end_date': result['predicted_end_date'],
                        'expected_end_date': expected_end_date.strftime('%Y-%m-%d')
                    })
                    print(f"⚠️  End date mismatch: {result['start_date']} + {predicted_duration} days ≠ {result['predicted_end_date']}")
                    
            except Exception as e:
                self.inconsistencies.append({
                    'type': 'end_date_parsing_error',
                    'scenario': f"{result['task_type']}|{result['material_status']}|{result['load_count']}",
                    'error': str(e)
                })
    
    def check_confidence_scores(self):
        """Check confidence score consistency"""
        print("\nChecking confidence scores...")
        
        api_results = [r for r in self.results if r['method'] == 'api_endpoint']
        
        for result in api_results:
            duration_conf = result.get('duration_confidence')
            cost_conf = result.get('cost_confidence')
            success_prob = result.get('success_probability')
            
            # Check if confidence scores are within valid ranges
            if duration_conf and (duration_conf < 0 or duration_conf > 100):
                self.inconsistencies.append({
                    'type': 'invalid_duration_confidence',
                    'scenario': f"{result['task_type']}|{result['material_status']}|{result['load_count']}",
                    'confidence': duration_conf
                })
                print(f"⚠️  Invalid duration confidence: {duration_conf}")
            
            if cost_conf and (cost_conf < 0 or cost_conf > 100):
                self.inconsistencies.append({
                    'type': 'invalid_cost_confidence',
                    'scenario': f"{result['task_type']}|{result['material_status']}|{result['load_count']}",
                    'confidence': cost_conf
                })
                print(f"⚠️  Invalid cost confidence: {cost_conf}")
            
            if success_prob and (success_prob < 0 or success_prob > 100):
                self.inconsistencies.append({
                    'type': 'invalid_success_probability',
                    'scenario': f"{result['task_type']}|{result['material_status']}|{result['load_count']}",
                    'probability': success_prob
                })
                print(f"⚠️  Invalid success probability: {success_prob}")
    
    def run_comprehensive_tests(self):
        """Run all tests"""
        print("=" * 60)
        print("COMPREHENSIVE PROJECT PREDICTION MODEL TESTING")
        print("=" * 60)
        
        # Test direct service
        self.test_direct_service()
        
        # Test API endpoint
        self.test_api_endpoint()
        
        # Analyze results
        self.analyze_duration_scaling()
        self.analyze_cost_consistency()
        self.analyze_end_date_consistency()
        self.check_confidence_scores()
        
        # Generate report
        self.generate_report()
    
    def generate_report(self):
        """Generate comprehensive test report"""
        print("\n" + "=" * 60)
        print("TEST REPORT")
        print("=" * 60)
        
        print(f"Total test scenarios: {len(self.results)}")
        print(f"Total inconsistencies found: {len(self.inconsistencies)}")
        
        if self.inconsistencies:
            print("\nINCONSISTENCIES FOUND:")
            print("-" * 40)
            
            # Group by type
            inconsistency_types = {}
            for inc in self.inconsistencies:
                inc_type = inc['type']
                if inc_type not in inconsistency_types:
                    inconsistency_types[inc_type] = []
                inconsistency_types[inc_type].append(inc)
            
            for inc_type, issues in inconsistency_types.items():
                print(f"\n{inc_type.upper()} ({len(issues)} issues):")
                for issue in issues[:5]:  # Show first 5 examples
                    print(f"  - {issue.get('scenario', 'Unknown')}: {issue.get('error', issue.get('description', 'No details'))}")
                if len(issues) > 5:
                    print(f"  ... and {len(issues) - 5} more")
        
        # Save detailed results
        with open('/home/d4rk_m3ta/Desktop/COSC300 BI Platform/prediction_test_results.json', 'w') as f:
            json.dump({
                'results': self.results,
                'inconsistencies': self.inconsistencies,
                'summary': {
                    'total_scenarios': len(self.results),
                    'total_inconsistencies': len(self.inconsistencies),
                    'inconsistency_types': len(set(inc['type'] for inc in self.inconsistencies))
                }
            }, f, indent=2, default=str)
        
        print(f"\nDetailed results saved to: prediction_test_results.json")
        
        return len(self.inconsistencies) == 0

if __name__ == "__main__":
    tester = ProjectPredictionTester()
    success = tester.run_comprehensive_tests()
    
    if success:
        print("\n✅ All tests passed! No inconsistencies found.")
        sys.exit(0)
    else:
        print("\n❌ Tests failed! Inconsistencies found.")
        sys.exit(1)







