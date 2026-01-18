#!/usr/bin/env python
"""
Test full prediction pipeline to debug the issue
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.models.fraud_model import ClaimApprovalPredictor
import logging
import numpy as np

logging.basicConfig(level=logging.DEBUG, format='%(levelname)s - %(message)s')

# Low-risk case that should be approved
test_features = {
    'claim_amount': 2500,
    'claim_frequency': 0,
    'years_as_customer': 12,
    'policyholder_age': 55,
    'policy_type': 'Home',
    'claim_reason': 'property_damage',
    'policy_deductible': 2500,
    'coverage_amount': 200000,
    'days_since_last_claim': 1200,
    'claim_count_last_year': 0
}

predictor = ClaimApprovalPredictor()

print("\n" + "="*70)
print("FULL PIPELINE DEBUG TEST")
print("="*70)
print(f"\nTest case: Low-risk, should be APPROVED")
print(f"Features: {test_features}\n")

# Manual feature vector construction to match training
policy_type_map = {'Auto': 1, 'Health': 2, 'Home': 3, 'Dental': 4, 'Travel': 5, 'Life': 6, 'Pet': 7}
claim_reason_map = {
    'accident': 0, 'medical_expense': 1, 'property_damage': 2, 
    'theft': 3, 'illness': 4, 'fire': 5, 'vandalism': 6, 'collision': 7, 'emergency': 8
}

claim_amount = float(test_features.get('claim_amount', 5000))
claim_frequency = float(test_features.get('claim_frequency', 0))
years_as_customer = float(test_features.get('years_as_customer', 1))
policyholder_age = float(test_features.get('policyholder_age', 40))
policy_type_encoded = float(policy_type_map.get(test_features.get('policy_type', 'Auto'), 1))
claim_reason_encoded = float(claim_reason_map.get(test_features.get('claim_reason', 'accident'), 0))
policy_deductible = float(test_features.get('policy_deductible', 500))
coverage_amount = float(test_features.get('coverage_amount', claim_amount * 5))
days_since_last_claim = float(test_features.get('days_since_last_claim', 365))
claim_count_last_year = float(test_features.get('claim_count_last_year', claim_frequency))

# Engineered features
claim_to_coverage = claim_amount / max(coverage_amount, 1)
deductible_ratio = min(policy_deductible / max(claim_amount, 1), 10)
frequency_indicator = 1 if claim_frequency > 3 else 0
recency_score = 1 / (1 + np.exp(-(days_since_last_claim - 300) / 100))
customer_reliability = np.log1p(years_as_customer * 10)
age_category = min(int((policyholder_age - 18) / 15), 4)

feature_vector = np.array([[
    claim_amount,
    claim_frequency,
    years_as_customer,
    policyholder_age,
    policy_type_encoded,
    claim_reason_encoded,
    policy_deductible,
    coverage_amount,
    days_since_last_claim,
    claim_count_last_year,
    claim_to_coverage,
    deductible_ratio,
    frequency_indicator,
    recency_score,
    customer_reliability,
    age_category
]])

print(f"Manual feature vector shape: {feature_vector.shape}")
print(f"Manual feature vector:\n{feature_vector[0]}\n")

# Scale it
scaled = predictor.scaler.transform(feature_vector)
print(f"Scaled feature vector:\n{scaled[0]}\n")

# Make prediction
prob = predictor.model.predict_proba(scaled)[0]
pred = predictor.model.predict(scaled)[0]

print(f"Raw prediction: {pred}")
print(f"Raw probabilities: {prob}")
print(f"Probability interpretation:")
print(f"  - prob[0] (class 0): {prob[0]:.4f}")
print(f"  - prob[1] (class 1): {prob[1]:.4f}")
print(f"\nInterpretation: Class 1 = Approval, so approval_prob = {prob[1]:.4f}")
print(f"Prediction: {'Approved' if prob[1] > 0.5 else 'Rejected'}")

# Now test using the predictor method
print("\n" + "-"*70)
print("Testing via predictor.predict_approval():")
approval_prob, label = predictor.predict_approval(test_features)
print(f"Approval probability: {approval_prob:.4f}")
print(f"Label: {label}")
