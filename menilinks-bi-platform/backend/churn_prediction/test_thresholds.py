#!/usr/bin/env python3
"""
Test script to verify the new churn risk thresholds
"""

def test_risk_classification(churn_probability):
    """
    Test the risk classification logic with the new thresholds
    """
    # New thresholds as per requirements
    high_risk_threshold = 0.7      # 70% - 100% = High Risk
    medium_risk_threshold = 0.4    # 40% - 69% = Medium Risk
    # 0% - 39% = Low Risk
    
    if churn_probability >= high_risk_threshold:
        risk_segment = "High"
    elif churn_probability >= medium_risk_threshold:
        risk_segment = "Medium"
    else:
        risk_segment = "Low"
    
    return risk_segment

def main():
    """Test various churn probability values"""
    test_cases = [
        (0.0, "0%"),
        (0.25, "25%"),
        (0.39, "39%"),
        (0.4, "40%"),
        (0.55, "55%"),
        (0.69, "69%"),
        (0.7, "70%"),
        (0.814, "81.4%"),  # The problematic case
        (0.85, "85%"),
        (1.0, "100%")
    ]
    
    print("Testing New Churn Risk Thresholds")
    print("=" * 50)
    print("Thresholds:")
    print("  Low Risk:    0% - 39%")
    print("  Medium Risk: 40% - 69%")
    print("  High Risk:   70% - 100%")
    print("=" * 50)
    
    for prob, prob_str in test_cases:
        risk = test_risk_classification(prob)
        print(f"Churn Probability: {prob_str:>6} -> Risk: {risk}")
    
    print("=" * 50)
    print("Note: 81.4% should now be classified as HIGH risk")

if __name__ == "__main__":
    main()
