#!/usr/bin/env python
"""
Diagnostic script to understand model label interpretation
"""
import joblib
import os

model_path = 'ml_training/models/approval_model_ultimate.pkl'
if os.path.exists(model_path):
    model = joblib.load(model_path)
    print("Model loaded successfully")
    print(f"Model type: {type(model)}")
    print(f"Model classes: {model.classes_ if hasattr(model, 'classes_') else 'N/A'}")
    print(f"Has predict_proba: {hasattr(model, 'predict_proba')}")
    
    # Check base estimators
    if hasattr(model, 'named_estimators_'):
        print(f"\nBase estimators:")
        for name, est in model.named_estimators_.items():
            if hasattr(est, 'classes_'):
                print(f"  {name}: classes = {est.classes_}")
    
    # Test prediction
    import numpy as np
    test_vector = np.array([[  # Low-risk case
        2500,    # claim_amount (low)
        0,       # claim_frequency (none)
        12,      # years_as_customer (loyal)
        55,      # policyholder_age (mature)
        3,       # policy_type_encoded
        0,       # claim_reason_encoded
        2500,    # policy_deductible
        200000,  # coverage_amount
        1200,    # days_since_last_claim (long ago)
        0,       # claim_count_last_year
        0.0125,  # claim_to_coverage
        1.0,     # deductible_ratio
        0,       # frequency_indicator
        0.731,   # recency_score
        2.83,    # customer_reliability
        2        # age_category
    ]])
    
    pred = model.predict(test_vector)
    proba = model.predict_proba(test_vector)
    
    print(f"\nTest prediction:")
    print(f"  predict(): {pred[0]}")
    print(f"  predict_proba(): {proba[0]}")
    print(f"  proba[1]: {proba[0][1]} (should be approval probability)")
else:
    print(f"Model not found at: {model_path}")
