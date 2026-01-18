#!/usr/bin/env python
"""
Debug scaling and feature transformation
"""
import joblib
import numpy as np
import os

scaler_path = 'ml_training/models/scaler_ultimate.pkl'
if os.path.exists(scaler_path):
    scaler = joblib.load(scaler_path)
    print(f"Scaler loaded: {type(scaler)}")
    print(f"Scaler params:")
    print(f"  Mean: {scaler.mean_[:5]}...")
    print(f"  Scale: {scaler.scale_[:5]}...")
    
    # Test scaling
    test_vector = np.array([[  # Low-risk case (unscaled)
        2500,    # claim_amount
        0,       # claim_frequency
        12,      # years_as_customer
        55,      # policyholder_age
        3,       # policy_type_encoded
        0,       # claim_reason_encoded
        2500,    # policy_deductible
        200000,  # coverage_amount
        1200,    # days_since_last_claim
        0,       # claim_count_last_year
        0.0125,  # claim_to_coverage
        1.0,     # deductible_ratio
        0,       # frequency_indicator
        0.731,   # recency_score
        2.83,    # customer_reliability
        2        # age_category
    ]])
    
    scaled = scaler.transform(test_vector)
    print(f"\nOriginal feature vector:\n{test_vector[0]}")
    print(f"\nScaled feature vector:\n{scaled[0]}")
    
else:
    print(f"Scaler not found at: {scaler_path}")
