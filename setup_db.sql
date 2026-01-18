-- Create database
CREATE DATABASE IF NOT EXISTS insurance_claims;
USE insurance_claims;

-- Import schema
SOURCE database/schema.sql;

-- Import sample data
SOURCE database/sample_data.sql;

-- Verify setup
SELECT COUNT(*) as users_count FROM users;
SELECT COUNT(*) as claims_count FROM claims;
SELECT COUNT(*) as predictions_count FROM predictions;

SHOW TABLES;
