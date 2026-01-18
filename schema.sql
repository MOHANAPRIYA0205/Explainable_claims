-- Create Database
CREATE DATABASE IF NOT EXISTS insurance_claims;
USE insurance_claims;

-- Users Table
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('customer', 'admin', 'underwriter') DEFAULT 'customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Claims Table
CREATE TABLE claims (
    claim_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    policy_number VARCHAR(50) NOT NULL,
    claim_amount DECIMAL(10, 2) NOT NULL,
    claim_reason VARCHAR(255) NOT NULL,
    claim_description TEXT,
    claim_date DATE NOT NULL,
    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    claim_status ENUM('pending', 'approved', 'rejected', 'under_review') DEFAULT 'pending',
    policy_type VARCHAR(50),
    policyholder_age INT,
    claim_frequency INT DEFAULT 0,
    years_as_customer INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    INDEX idx_user_claim (user_id),
    INDEX idx_claim_status (claim_status)
);

-- Predictions Table
CREATE TABLE predictions (
    prediction_id INT PRIMARY KEY AUTO_INCREMENT,
    claim_id INT UNIQUE NOT NULL,
    model_version VARCHAR(20),
    approval_probability FLOAT NOT NULL,
    prediction_label ENUM('approved', 'rejected') NOT NULL,
    fraud_risk_score FLOAT NOT NULL,
    fraud_risk_label ENUM('low', 'medium', 'high') NOT NULL,
    confidence_score FLOAT NOT NULL,
    model_accuracy FLOAT,
    prediction_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (claim_id) REFERENCES claims(claim_id),
    INDEX idx_prediction_claim (claim_id)
);

-- Explanations Table
CREATE TABLE explanations (
    explanation_id INT PRIMARY KEY AUTO_INCREMENT,
    prediction_id INT UNIQUE NOT NULL,
    shap_explanation JSON,
    lime_explanation JSON,
    text_explanation TEXT,
    key_factors JSON,
    feature_importance JSON,
    explanation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (prediction_id) REFERENCES predictions(prediction_id),
    INDEX idx_explanation_prediction (prediction_id)
);

-- Audit Logs Table
CREATE TABLE audit_logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    claim_id INT,
    user_id INT,
    action VARCHAR(100) NOT NULL,
    action_type ENUM('view', 'update', 'override', 'approve', 'reject', 'login') NOT NULL,
    previous_status VARCHAR(50),
    new_status VARCHAR(50),
    reason TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45),
    FOREIGN KEY (claim_id) REFERENCES claims(claim_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    INDEX idx_audit_timestamp (timestamp),
    INDEX idx_audit_user (user_id)
);

-- Model Performance Metrics Table
CREATE TABLE model_metrics (
    metric_id INT PRIMARY KEY AUTO_INCREMENT,
    model_version VARCHAR(20),
    accuracy FLOAT,
    precision FLOAT,
    recall FLOAT,
    f1_score FLOAT,
    auc_score FLOAT,
    training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sample_size INT,
    notes TEXT,
    is_active BOOLEAN DEFAULT FALSE
);

-- Create Indexes for Performance
CREATE INDEX idx_claims_user ON claims(user_id);
CREATE INDEX idx_claims_status ON claims(claim_status);
CREATE INDEX idx_predictions_claim ON predictions(claim_id);
CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);

-- Create Views for Analytics
CREATE VIEW claim_statistics AS
SELECT 
    COUNT(*) as total_claims,
    SUM(CASE WHEN claim_status = 'approved' THEN 1 ELSE 0 END) as approved_claims,
    SUM(CASE WHEN claim_status = 'rejected' THEN 1 ELSE 0 END) as rejected_claims,
    AVG(claim_amount) as avg_claim_amount,
    SUM(claim_amount) as total_claim_amount
FROM claims;

CREATE VIEW fraud_summary AS
SELECT 
    SUM(CASE WHEN fraud_risk_label = 'high' THEN 1 ELSE 0 END) as high_risk_count,
    SUM(CASE WHEN fraud_risk_label = 'medium' THEN 1 ELSE 0 END) as medium_risk_count,
    SUM(CASE WHEN fraud_risk_label = 'low' THEN 1 ELSE 0 END) as low_risk_count
FROM predictions;

COMMIT;
