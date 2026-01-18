"""
Direct test of the approval predictor
"""
import sys
sys.path.insert(0, r'c:\Users\mmoha\explainable-ai-insurance\backend')

from app.models.fraud_model import ClaimApprovalPredictor
from app.config import Config

print("Model path:", Config.MODEL_PATH)
print("Approval threshold:", Config.APPROVAL_THRESHOLD)

predictor = ClaimApprovalPredictor()

# Test case 1: Should be APPROVED
test_case = {
    'claim_amount': 1500,
    'claim_frequency': 0,
    'years_as_customer': 12,
    'policyholder_age': 35,
    'policy_type': 'Health'
}

prob, label = predictor.predict_approval(test_case)
print(f"\n✅ Test Case 1 (Should be APPROVED):")
print(f"   Features: {test_case}")
print(f"   Probability: {prob:.4f}")
print(f"   Label: {label}")
print(f"   Expected: approved")
print(f"   Result: {'✅ PASS' if label == 'approved' else '❌ FAIL'}")

# Test case 2: Should be REJECTED  
test_case2 = {
    'claim_amount': 45000,
    'claim_frequency': 3,
    'years_as_customer': 1,
    'policyholder_age': 22,
    'policy_type': 'Auto'
}

prob2, label2 = predictor.predict_approval(test_case2)
print(f"\n❌ Test Case 2 (Should be REJECTED):")
print(f"   Features: {test_case2}")
print(f"   Probability: {prob2:.4f}")
print(f"   Label: {label2}")
print(f"   Expected: rejected")
print(f"   Result: {'✅ PASS' if label2 == 'rejected' else '❌ FAIL'}")
