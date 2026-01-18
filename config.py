import os
from datetime import timedelta

class Config:
    """Base Configuration"""
    DEBUG = False
    TESTING = False
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Database Configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'insurance_claims')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    
    # Model paths
    MODEL_PATH = os.path.join(os.path.dirname(__file__), '../ml_training/models')
    
    # API Configuration
    API_TITLE = 'Explainable AI Insurance Claims API'
    API_VERSION = '1.0.0'
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5000,http://localhost:3000').split(',')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Model Configuration
    APPROVAL_THRESHOLD = 0.45  # Adjusted for better approval of legitimate claims
    FRAUD_THRESHOLD = 0.6
    MODEL_VERSION = '1.0'


class DevelopmentConfig(Config):
    """Development Configuration"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Production Configuration"""
    DEBUG = False
    TESTING = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')  # Must be set in production


class TestingConfig(Config):
    """Testing Configuration"""
    TESTING = True
    DEBUG = True
    DB_NAME = 'insurance_claims_test'


# Configuration selector
config_name = os.getenv('FLASK_ENV', 'development')
config_dict = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig
}
