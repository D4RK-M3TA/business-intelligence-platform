#!/usr/bin/env python3
"""
Comprehensive What-If Scenario Testing Script
Tests all scenario types and validates results for consistency
"""

import requests
import json
import time
from typing import Dict, List, Tuple

BASE_URL = "http://localhost:8000/api/v1/scenarios"

# Define all test scenarios
TEST_SCENARIOS = [
    {
        "name": "Cost Optimization Test",
        "description": "Reduce operational costs to improve profitability",
        "scenario_type": "combined",
        "changes": {
            "Labor_Expense": -0.15,
            "Utilities_Expense": -0.10,
            "Maintenance_Expense": -0.20,
            "Admin_Expense": -0.10
        },
        "expected": {
            "cost_should_decrease": True,
            "profit_should_increase": True
        }
    },
    {
        "name": "Price Increase Test",
        "description": "Increase selling prices to boost revenue",
        "scenario_type": "combined",
        "changes": {
            "Sale_Price_per_KG": 0.20,
            "Cost_Price_per_KG": 0.05
        },
        "expected": {
            "revenue_should_increase": True,
            "profit_should_increase": True
        }
    },
    {
        "name": "Volume Expansion Test",
        "description": "Increase production volume",
        "scenario_type": "combined",
        "changes": {
            "Quantity_KG": 0.30,
            "Labor_Expense": 0.15,
            "Utilities_Expense": 0.20
        },
        "expected": {
            "revenue_should_increase": True,
            "cost_should_increase": True
        }
    },
    {
        "name": "Market Volatility Test",
        "description": "Simulate market price fluctuations",
        "scenario_type": "combined",
        "changes": {
            "Chrome_Ore_Price_ZAR_per_tonne": 0.25,
            "Sale_Price_per_KG": 0.15
        },
        "expected": {
            "revenue_should_increase": True
        }
    },
    {
        "name": "Efficiency Improvement Test",
        "description": "Improve operational efficiency",
        "scenario_type": "combined",
        "changes": {
            "Labor_Expense": -0.10,
            "Utilities_Expense": -0.15,
            "Maintenance_Expense": -0.10,
            "Quantity_KG": 0.20
        },
        "expected": {
            "cost_should_decrease": True,
            "profit_should_increase": True,
            "revenue_should_increase": True
        }
    },
    {
        "name": "Extreme Cost Reduction Test",
        "description": "Test extreme cost reduction scenario",
        "scenario_type": "combined",
        "changes": {
            "Labor_Expense": -0.50,
            "Utilities_Expense": -0.50,
            "Maintenance_Expense": -0.50,
            "Chemicals_Expense": -0.50,
            "Admin_Expense": -0.50
        },
        "expected": {
            "cost_should_decrease": True,
            "profit_should_increase": True
        }
    },
    {
        "name": "Extreme Price Increase Test",
        "description": "Test extreme price increase scenario",
        "scenario_type": "combined",
        "changes": {
            "Sale_Price_per_KG": 1.00,  # 100% increase
        },
        "expected": {
            "revenue_should_increase": True,
            "profit_should_increase": True
        }
    },
    {
        "name": "Cost Increase Test",
        "description": "Test scenario where costs increase",
        "scenario_type": "combined",
        "changes": {
            "Labor_Expense": 0.30,
            "Utilities_Expense": 0.25,
            "Maintenance_Expense": 0.20
        },
        "expected": {
            "cost_should_increase": True,
            "profit_should_decrease": True
        }
    },
    {
        "name": "Price Decrease Test",
        "description": "Test scenario where prices decrease",
        "scenario_type": "combined",
        "changes": {
            "Sale_Price_per_KG": -0.20,
        },
        "expected": {
            "revenue_should_decrease": True,
            "profit_should_decrease": True
        }
    },
    {
        "name": "No Change Test",
        "description": "Test baseline scenario with no changes",
        "scenario_type": "combined",
        "changes": {},
        "expected": {
            "no_change": True
        }
    },
    {
        "name": "Mixed Scenario Test",
        "description": "Test mixed changes (some increase, some decrease)",
        "scenario_type": "combined",
        "changes": {
            "Sale_Price_per_KG": 0.15,
            "Labor_Expense": 0.10,
            "Utilities_Expense": -0.05,
            "Quantity_KG": 0.10
        },
        "expected": {
            "revenue_should_increase": True
        }
    }
]


class WhatIfTester:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.results = []
        self.errors = []
        
    def create_scenario(self, scenario_data: Dict) -> Tuple[bool, str, Dict]:
        """Create a scenario and return (success, scenario_id, response)"""
        try:
            response = requests.post(
                f"{self.base_url}/scenarios/create/",
                json=scenario_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                scenario_id = data.get('id') or data.get('scenario_id')
                return True, scenario_id, data
            else:
                return False, None, {"error": f"HTTP {response.status_code}", "body": response.text}
        except Exception as e:
            return False, None, {"error": str(e)}
    
    def run_scenario(self, scenario_id: str) -> Tuple[bool, Dict]:
        """Run scenario analysis and return (success, results)"""
        try:
            response = requests.post(
                f"{self.base_url}/scenarios/{scenario_id}/run/",
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                return True, data
            else:
                return False, {"error": f"HTTP {response.status_code}", "body": response.text}
        except Exception as e:
            return False, {"error": str(e)}
    
    def validate_results(self, scenario_name: str, results: Dict, expected: Dict) -> Tuple[bool, List[str]]:
        """Validate results against expected outcomes"""
        issues = []
        
        # Extract analysis results
        res = results.get('results', {})
        inner = res.get('analysis_results') or res
        analysis = inner if isinstance(inner, dict) else {}
        predictions = analysis.get('predictions', {})
        scenario_data = analysis.get('scenario', {})
        base = scenario_data.get('base', {})
        changes = scenario_data.get('changes', {})
        
        # Get key metrics
        net_profit = predictions.get('net_profit', 0)
        total_cost = predictions.get('total_cost', 0)
        
        # Calculate derived metrics
        base_sale_price = base.get('Sale_Price_per_KG', 100)
        base_cost_price = base.get('Cost_Price_per_KG', 60)
        base_quantity = base.get('Quantity_KG', 1000)
        
        scenario_sale_price = base_sale_price * (1 + changes.get('Sale_Price_per_KG', 0))
        scenario_quantity = base_quantity * (1 + changes.get('Quantity_KG', 0))
        
        base_revenue = base_sale_price * base_quantity
        scenario_revenue = scenario_sale_price * scenario_quantity
        
        # Calculate base costs
        base_expenses = sum([
            base.get('Labor_Expense', 0),
            base.get('Utilities_Expense', 0),
            base.get('Maintenance_Expense', 0),
            base.get('Chemicals_Expense', 0),
            base.get('Admin_Expense', 0)
        ])
        
        scenario_expenses = sum([
            base.get('Labor_Expense', 0) * (1 + changes.get('Labor_Expense', 0)),
            base.get('Utilities_Expense', 0) * (1 + changes.get('Utilities_Expense', 0)),
            base.get('Maintenance_Expense', 0) * (1 + changes.get('Maintenance_Expense', 0)),
            base.get('Chemicals_Expense', 0) * (1 + changes.get('Chemicals_Expense', 0)),
            base.get('Admin_Expense', 0) * (1 + changes.get('Admin_Expense', 0))
        ])
        
        base_net_profit = base_revenue - (base_cost_price * base_quantity) - base_expenses
        
        # Validate expectations
        if expected.get('revenue_should_increase'):
            if scenario_revenue <= base_revenue:
                issues.append(f"Revenue did not increase: base={base_revenue:.2f}, scenario={scenario_revenue:.2f}")
        
        if expected.get('revenue_should_decrease'):
            if scenario_revenue >= base_revenue:
                issues.append(f"Revenue did not decrease: base={base_revenue:.2f}, scenario={scenario_revenue:.2f}")
        
        if expected.get('cost_should_decrease'):
            if scenario_expenses >= base_expenses:
                issues.append(f"Costs did not decrease: base={base_expenses:.2f}, scenario={scenario_expenses:.2f}")
        
        if expected.get('cost_should_increase'):
            if scenario_expenses <= base_expenses:
                issues.append(f"Costs did not increase: base={base_expenses:.2f}, scenario={scenario_expenses:.2f}")
        
        if expected.get('profit_should_increase'):
            if net_profit <= base_net_profit:
                issues.append(f"Profit did not increase: base={base_net_profit:.2f}, scenario={net_profit:.2f}")
        
        if expected.get('profit_should_decrease'):
            if net_profit >= base_net_profit:
                issues.append(f"Profit did not decrease: base={base_net_profit:.2f}, scenario={net_profit:.2f}")
        
        if expected.get('no_change'):
            if abs(scenario_revenue - base_revenue) > 0.01 or abs(scenario_expenses - base_expenses) > 0.01:
                issues.append(f"Expected no change but found differences")
        
        # Check for NaN or invalid values
        if net_profit != net_profit or total_cost != total_cost:  # NaN check
            issues.append("Found NaN values in results")
        
        if net_profit == 0 and total_cost == 0 and len(changes) > 0:
            issues.append("All metrics are zero despite having changes")
        
        return len(issues) == 0, issues
    
    def run_test(self, test_scenario: Dict):
        """Run a single test scenario"""
        print(f"\n{'='*80}")
        print(f"Testing: {test_scenario['name']}")
        print(f"Description: {test_scenario['description']}")
        print(f"Changes: {json.dumps(test_scenario['changes'], indent=2)}")
        print(f"{'='*80}")
        
        # Create scenario
        print("Creating scenario...", end=" ")
        success, scenario_id, response = self.create_scenario({
            "name": test_scenario['name'],
            "description": test_scenario['description'],
            "scenario_type": test_scenario['scenario_type'],
            "changes": test_scenario['changes']
        })
        
        if not success:
            print(f"❌ FAILED")
            print(f"Error: {response}")
            self.errors.append({
                "scenario": test_scenario['name'],
                "stage": "create",
                "error": response
            })
            return
        
        print(f"✅ Created (ID: {scenario_id})")
        
        # Small delay to ensure DB consistency
        time.sleep(0.5)
        
        # Run analysis
        print("Running analysis...", end=" ")
        success, results = self.run_scenario(scenario_id)
        
        if not success:
            print(f"❌ FAILED")
            print(f"Error: {results}")
            self.errors.append({
                "scenario": test_scenario['name'],
                "stage": "run",
                "error": results
            })
            return
        
        print("✅ Completed")
        
        # Validate results
        print("Validating results...", end=" ")
        valid, issues = self.validate_results(
            test_scenario['name'],
            results,
            test_scenario['expected']
        )
        
        if valid:
            print("✅ PASSED")
            self.results.append({
                "scenario": test_scenario['name'],
                "status": "PASSED",
                "scenario_id": scenario_id
            })
        else:
            print("❌ FAILED")
            for issue in issues:
                print(f"  ⚠️  {issue}")
            self.errors.append({
                "scenario": test_scenario['name'],
                "stage": "validation",
                "issues": issues,
                "results": results
            })
            self.results.append({
                "scenario": test_scenario['name'],
                "status": "FAILED",
                "scenario_id": scenario_id,
                "issues": issues
            })
        
        # Extract and display key metrics
        res = results.get('results', {})
        inner = res.get('analysis_results') or res
        analysis = inner if isinstance(inner, dict) else {}
        predictions = analysis.get('predictions', {})
        
        print(f"\nKey Metrics:")
        print(f"  Net Profit: R{predictions.get('net_profit', 0):,.2f}")
        print(f"  Total Cost: R{predictions.get('total_cost', 0):,.2f}")
        print(f"  Duration: {predictions.get('project_duration', 0):.1f} days")
    
    def run_all_tests(self):
        """Run all test scenarios"""
        print("\n" + "="*80)
        print("WHAT-IF SCENARIO COMPREHENSIVE TEST SUITE")
        print("="*80)
        
        for scenario in TEST_SCENARIOS:
            self.run_test(scenario)
            time.sleep(0.5)  # Small delay between tests
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        
        passed = len([r for r in self.results if r['status'] == 'PASSED'])
        failed = len([r for r in self.results if r['status'] == 'FAILED'])
        total = len(self.results)
        
        print(f"\nTotal Tests: {total}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {failed} ❌")
        print(f"Success Rate: {(passed/total*100):.1f}%")
        
        if failed > 0:
            print("\n" + "-"*80)
            print("FAILED TESTS:")
            print("-"*80)
            for result in self.results:
                if result['status'] == 'FAILED':
                    print(f"\n❌ {result['scenario']}")
                    if 'issues' in result:
                        for issue in result['issues']:
                            print(f"   - {issue}")
        
        if self.errors:
            print("\n" + "-"*80)
            print("ERRORS:")
            print("-"*80)
            for error in self.errors:
                print(f"\n❌ {error['scenario']} ({error['stage']})")
                if 'error' in error:
                    print(f"   Error: {error['error']}")
                if 'issues' in error:
                    for issue in error['issues']:
                        print(f"   - {issue}")
        
        print("\n" + "="*80)
        
        # Fix: only return False if there are actual failures
        return len(self.errors) == 0 and passed == total


def main():
    """Main test runner"""
    tester = WhatIfTester(BASE_URL)
    
    try:
        all_passed = tester.run_all_tests()
        
        if all_passed:
            print("\n🎉 All tests passed! The What-If scenario system is working correctly.")
            return 0
        else:
            print("\n⚠️  Some tests failed. Please review the issues above.")
            return 1
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        return 130
    except Exception as e:
        print(f"\n\n❌ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())

