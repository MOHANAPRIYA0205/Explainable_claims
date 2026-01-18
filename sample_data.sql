-- Insert Sample Users
INSERT INTO users (username, email, password_hash, role, is_active) VALUES
('john_doe', 'john@example.com', 'hashed_password_1', 'customer', TRUE),
('jane_smith', 'jane@example.com', 'hashed_password_2', 'customer', TRUE),
('admin_user', 'admin@insurance.com', 'hashed_admin_password', 'admin', TRUE),
('underwriter_1', 'underwriter@insurance.com', 'hashed_underwriter_password', 'underwriter', TRUE),
('michael_brown', 'michael@example.com', 'hashed_password_3', 'customer', TRUE);

-- Insert Sample Claims
INSERT INTO claims (user_id, policy_number, claim_amount, claim_reason, claim_description, claim_date, claim_status, policy_type, policyholder_age, claim_frequency, years_as_customer) VALUES
(1, 'POL-2024-001', 5000.00, 'Car accident', 'Minor collision on highway', '2024-12-15', 'pending', 'Auto', 35, 1, 5),
(2, 'POL-2024-002', 2500.00, 'Medical expense', 'Emergency room visit', '2024-12-18', 'approved', 'Health', 42, 0, 3),
(3, 'POL-2024-003', 15000.00, 'Property damage', 'Roof damage from storm', '2024-12-10', 'under_review', 'Home', 55, 2, 8),
(1, 'POL-2024-004', 1200.00, 'Dental procedure', 'Root canal treatment', '2024-12-20', 'approved', 'Dental', 35, 0, 5),
(4, 'POL-2024-005', 8500.00, 'Auto collision', 'Side-impact accident', '2024-12-19', 'rejected', 'Auto', 28, 3, 2),
(5, 'POL-2024-006', 3000.00, 'Water damage', 'Basement flooding', '2024-12-17', 'pending', 'Home', 60, 0, 12),
(2, 'POL-2024-007', 450.00, 'Prescription refill', 'Regular medication', '2024-12-21', 'approved', 'Health', 42, 1, 3);

-- Insert Sample Predictions
INSERT INTO predictions (claim_id, model_version, approval_probability, prediction_label, fraud_risk_score, fraud_risk_label, confidence_score, model_accuracy) VALUES
(1, '1.0', 0.78, 'approved', 0.15, 'low', 0.85, 0.92),
(2, '1.0', 0.92, 'approved', 0.08, 'low', 0.95, 0.92),
(3, '1.0', 0.45, 'rejected', 0.35, 'medium', 0.88, 0.92),
(4, '1.0', 0.88, 'approved', 0.05, 'low', 0.93, 0.92),
(5, '1.0', 0.22, 'rejected', 0.72, 'high', 0.91, 0.92),
(6, '1.0', 0.65, 'approved', 0.20, 'low', 0.82, 0.92),
(7, '1.0', 0.95, 'approved', 0.02, 'low', 0.98, 0.92);

-- Insert Sample Explanations
INSERT INTO explanations (prediction_id, text_explanation, key_factors, feature_importance) VALUES
(1, 'Claim approved. Policyholder has good history with 5 years of membership. Claim amount is reasonable for type of incident. Fraud risk is low.', 
JSON_OBJECT('factor1', 'Long customer tenure', 'factor2', 'Reasonable claim amount', 'factor3', 'Low fraud indicators'),
JSON_OBJECT('tenure', 0.35, 'claim_amount', 0.25, 'fraud_score', 0.20, 'age', 0.15, 'frequency', 0.05)),

(2, 'Claim approved. Medical expenses are standard for ER visit. No fraud indicators detected. Policyholder is low-risk customer.',
JSON_OBJECT('factor1', 'Medical expense verification', 'factor2', 'Zero claims history', 'factor3', 'Legitimate provider'),
JSON_OBJECT('claim_type', 0.40, 'fraud_score', 0.25, 'claim_amount', 0.20, 'frequency', 0.10, 'provider', 0.05)),

(3, 'Claim under review. High claim amount with storm damage. Requires inspection. Medium fraud risk detected due to high claim-to-value ratio.',
JSON_OBJECT('factor1', 'High claim amount', 'factor2', 'Medium fraud indicators', 'factor3', 'Requires inspection'),
JSON_OBJECT('claim_amount', 0.40, 'fraud_score', 0.35, 'claim_type', 0.15, 'seasonality', 0.10)),

(4, 'Claim approved. Routine dental procedure with standard cost. No red flags. Low risk customer.',
JSON_OBJECT('factor1', 'Standard procedure cost', 'factor2', 'Verified provider', 'factor3', 'No anomalies'),
JSON_OBJECT('claim_amount', 0.30, 'claim_type', 0.35, 'fraud_score', 0.20, 'frequency', 0.15)),

(5, 'Claim rejected. Policyholder has 3 claims in 2 years (high frequency). High fraud risk score (0.72). Pattern suggests potential fraud.',
JSON_OBJECT('factor1', 'High claim frequency', 'factor2', 'High fraud risk score', 'factor3', 'Suspicious pattern'),
JSON_OBJECT('frequency', 0.45, 'fraud_score', 0.40, 'tenure', 0.10, 'claim_amount', 0.05)),

(6, 'Claim approved. Water damage claim with reasonable amount. Low fraud indicators. Property damage verified.',
JSON_OBJECT('factor1', 'Property verified', 'factor2', 'Reasonable claim amount', 'factor3', 'Low fraud risk'),
JSON_OBJECT('claim_type', 0.35, 'claim_amount', 0.30, 'fraud_score', 0.20, 'tenure', 0.15)),

(7, 'Claim approved. Routine prescription refill. Very low risk. Standard claim for regular customer.',
JSON_OBJECT('factor1', 'Regular prescription', 'factor2', 'Low amount', 'factor3', 'High frequency of this type'),
JSON_OBJECT('claim_type', 0.40, 'claim_amount', 0.25, 'frequency', 0.20, 'fraud_score', 0.15));

-- Insert Audit Logs
INSERT INTO audit_logs (claim_id, user_id, action, action_type, previous_status, new_status, reason) VALUES
(1, 1, 'Claim submitted', 'view', NULL, 'pending', 'Customer submitted new claim'),
(2, 2, 'Claim submitted', 'view', NULL, 'pending', 'Customer submitted new claim'),
(2, 3, 'Claim approved', 'approve', 'pending', 'approved', 'Automated approval by system'),
(3, 3, 'Claim submitted', 'view', NULL, 'pending', 'Customer submitted new claim'),
(3, 4, 'Claim moved to review', 'update', 'pending', 'under_review', 'High claim amount requires inspection'),
(5, 5, 'Claim submitted', 'view', NULL, 'pending', 'Customer submitted new claim'),
(5, 3, 'Claim rejected', 'reject', 'pending', 'rejected', 'High fraud risk due to claim frequency'),
(4, 1, 'Claim submitted', 'view', NULL, 'pending', 'Customer submitted new claim'),
(4, 3, 'Claim approved', 'approve', 'pending', 'approved', 'Automated approval by system');

-- Insert Model Metrics
INSERT INTO model_metrics (model_version, accuracy, precision, recall, f1_score, auc_score, sample_size, is_active, notes) VALUES
('1.0', 0.92, 0.88, 0.90, 0.89, 0.95, 5000, TRUE, 'XGBoost model trained on 5000 historical claims'),
('0.9', 0.89, 0.85, 0.87, 0.86, 0.92, 3000, FALSE, 'Previous model version - archived');
