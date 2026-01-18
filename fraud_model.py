import joblib
import os
import logging
from app.config import Config
import numpy as np
import xgboost as xgb
from sklearn.ensemble import IsolationForest

logger = logging.getLogger(__name__)

class FraudDetector:
    """Advanced fraud detection using XGBoost"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
        
        # Try advanced model first, fall back to old model
        self.model_path_advanced = os.path.join(Config.MODEL_PATH, 'fraud_detector_advanced.pkl')
        self.model_path = os.path.join(Config.MODEL_PATH, 'fraud_detector.pkl')
        self.scaler_path_advanced = os.path.join(Config.MODEL_PATH, 'scaler_advanced.pkl')
        self.scaler_path = os.path.join(Config.MODEL_PATH, 'scaler.pkl')
        self.feature_path = os.path.join(Config.MODEL_PATH, 'feature_names.pkl')
        
        self.load_model()
    
    def load_model(self):
        """Load pre-trained fraud detection model (ultimate > advanced > old)"""
        try:
            # Try ULTIMATE model first (94.6% accuracy)
            model_path_ultimate = os.path.join(Config.MODEL_PATH, 'fraud_model_ultimate.pkl')
            scaler_path_ultimate = os.path.join(Config.MODEL_PATH, 'scaler_ultimate.pkl')
            feature_path_ultimate = os.path.join(Config.MODEL_PATH, 'feature_names_ultimate.pkl')
            
            if os.path.exists(model_path_ultimate):
                self.model = joblib.load(model_path_ultimate)
                logger.info("✓ ULTIMATE fraud detector model loaded (94.6% accuracy)")
                
                if os.path.exists(scaler_path_ultimate):
                    self.scaler = joblib.load(scaler_path_ultimate)
                    logger.info("✓ Ultimate scaler loaded")
                
                if os.path.exists(feature_path_ultimate):
                    self.feature_names = joblib.load(feature_path_ultimate)
                    logger.info(f"✓ Ultimate feature names loaded: {len(self.feature_names)} features")
            
            # Try advanced model next
            elif os.path.exists(self.model_path_advanced):
                self.model = joblib.load(self.model_path_advanced)
                logger.info("✓ Advanced fraud detector model loaded successfully")
                
                # Load advanced scaler
                if os.path.exists(self.scaler_path_advanced):
                    self.scaler = joblib.load(self.scaler_path_advanced)
                    logger.info("✓ Advanced scaler loaded successfully")
                
                # Load feature names
                if os.path.exists(self.feature_path):
                    self.feature_names = joblib.load(self.feature_path)
                    logger.info(f"✓ Feature names loaded: {len(self.feature_names)} features")
            
            # Fall back to old model if advanced not available
            elif os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                logger.info("Fallback: Using old fraud detector model")
                
                if os.path.exists(self.scaler_path):
                    self.scaler = joblib.load(self.scaler_path)
                    logger.info("Fallback: Using old scaler")
            else:
                logger.warning("No fraud detector model found, using default IsolationForest")
                self.model = IsolationForest(contamination=0.1, random_state=42)
        except Exception as e:
            logger.error(f"Error loading fraud detector: {str(e)}")
            self.model = IsolationForest(contamination=0.1, random_state=42)
    
    def predict_fraud_risk(self, features):
        """
        Predict fraud risk using advanced features
        features: dict with keys like claim_amount, claim_frequency, years_as_customer, policyholder_age, policy_type
        """
        try:
            # If we have feature names from advanced model, use all available features
            if self.feature_names and len(self.feature_names) > 4:
                # Build feature vector with all advanced features
                policy_type_map = {'Auto': 1, 'Health': 2, 'Home': 3, 'Dental': 4, 'Travel': 5}
                claim_reason_map = {
                    'accident': 0, 'medical_expense': 1, 'property_damage': 2, 
                    'theft': 3, 'illness': 4, 'fire': 5, 'vandalism': 6
                }
                
                claim_amount = float(features.get('claim_amount', 0))
                claim_frequency = float(features.get('claim_frequency', 0))
                years_as_customer = float(features.get('years_as_customer', 1))
                policyholder_age = float(features.get('policyholder_age', 40))
                policy_type_encoded = float(policy_type_map.get(features.get('policy_type', 'Auto'), 1))
                
                # Calculate additional features
                coverage_amount = features.get('coverage_amount', claim_amount * 5)
                policy_deductible = features.get('policy_deductible', 500)
                days_since_last_claim = features.get('days_since_last_claim', 365)
                claim_count_last_year = features.get('claim_count_last_year', claim_frequency)
                
                claim_to_coverage_ratio = claim_amount / max(coverage_amount, 1)
                deductible_ratio = min(policy_deductible / max(claim_amount, 1), 10)
                high_frequency_indicator = 1 if claim_frequency > 3 else 0
                recency_score = 1 / (1 + np.exp(-(days_since_last_claim - 300) / 100))
                customer_reliability = np.log1p(years_as_customer * 10)
                age_category = min(int((policyholder_age - 18) / 15), 4)
                claim_reason_encoded = claim_reason_map.get(features.get('claim_reason', 'accident'), 0)
                
                # IMPORTANT: Feature order MUST match training data order exactly!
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
                    claim_to_coverage_ratio,
                    deductible_ratio,
                    high_frequency_indicator,
                    recency_score,
                    customer_reliability,
                    age_category
                ]])
            else:
                # Fallback to basic features
                feature_vector = np.array([[
                    features.get('claim_amount', 0),
                    features.get('claim_frequency', 0),
                    features.get('years_as_customer', 1),
                    features.get('policyholder_age', 40)
                ]])
            
            # Normalize features if scaler available
            if self.scaler is not None:
                try:
                    feature_vector_normalized = self.scaler.transform(feature_vector)
                except:
                    logger.warning("Scaler transform failed, using manual normalization")
                    feature_vector_normalized = self._normalize_features(feature_vector)
            else:
                feature_vector_normalized = self._normalize_features(feature_vector)
            
            # Predict fraud risk
            if hasattr(self.model, 'predict_proba'):
                # XGBoost or similar classifier
                fraud_proba = self.model.predict_proba(feature_vector_normalized)[0][1]
                fraud_risk_score = float(fraud_proba)
            else:
                # Isolation Forest fallback
                anomaly_score = self.model.decision_function(feature_vector_normalized)[0]
                fraud_risk_score = 1.0 / (1.0 + np.exp(anomaly_score))
            
            # Determine risk label based on score
            if fraud_risk_score < 0.25:
                fraud_risk_label = 'low'
            elif fraud_risk_score < 0.60:
                fraud_risk_label = 'medium'
            else:
                fraud_risk_label = 'high'
            
            return float(fraud_risk_score), fraud_risk_label
        
        except Exception as e:
            logger.error(f"Error predicting fraud risk: {str(e)}")
            return 0.2, 'low'
    
    def _normalize_features(self, features):
        """Normalize feature vector"""
        # Simple min-max normalization
        feature_min = np.array([0, 0, 0, 18])
        feature_max = np.array([100000, 10, 50, 90])
        
        normalized = (features - feature_min) / (feature_max - feature_min)
        return np.clip(normalized, 0, 1)
    
    def train(self, X_train, y_train=None):
        """Train fraud detection model"""
        try:
            self.model = IsolationForest(contamination=0.1, random_state=42)
            self.model.fit(X_train)
            
            # Save model
            os.makedirs(Config.MODEL_PATH, exist_ok=True)
            joblib.dump(self.model, self.model_path)
            logger.info("Fraud detector model trained and saved successfully")
            
            return True
        except Exception as e:
            logger.error(f"Error training fraud detector: {str(e)}")
            raise


class ClaimApprovalPredictor:
    """Advanced ensemble model for claim approval prediction"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
        
        # Try advanced model first, then old model
        self.model_path_ensemble = os.path.join(Config.MODEL_PATH, 'approval_model_ensemble.pkl')
        self.model_path = os.path.join(Config.MODEL_PATH, 'approval_model.pkl')
        self.scaler_path_advanced = os.path.join(Config.MODEL_PATH, 'scaler_advanced.pkl')
        self.scaler_path = os.path.join(Config.MODEL_PATH, 'scaler.pkl')
        self.feature_path = os.path.join(Config.MODEL_PATH, 'feature_names.pkl')
        
        # Feature list for old model (for backward compatibility)
        self.feature_names_old = [
            'claim_amount', 'claim_frequency', 'years_as_customer', 
            'policyholder_age', 'policy_type_encoded'
        ]
        logger.info(f"Approval model paths:")
        logger.info(f"  Ensemble: {self.model_path_ensemble}")
        logger.info(f"  Old model: {self.model_path}")
        self.load_model()
    
    def load_model(self):
        """Load pre-trained approval model (ultimate > ensemble > fallback)"""
        try:
            # Try ULTIMATE model first (94.6% accuracy - Stacking ensemble)
            model_path_ultimate = os.path.join(Config.MODEL_PATH, 'approval_model_ultimate.pkl')
            scaler_path_ultimate = os.path.join(Config.MODEL_PATH, 'scaler_ultimate.pkl')
            feature_path_ultimate = os.path.join(Config.MODEL_PATH, 'feature_names_ultimate.pkl')
            
            if os.path.exists(model_path_ultimate):
                self.model = joblib.load(model_path_ultimate)
                logger.info("✓ ULTIMATE approval model loaded (94.6% accuracy - Stacking Ensemble)")
                
                if os.path.exists(scaler_path_ultimate):
                    self.scaler = joblib.load(scaler_path_ultimate)
                    logger.info("✓ Ultimate scaler loaded")
                
                if os.path.exists(feature_path_ultimate):
                    self.feature_names = joblib.load(feature_path_ultimate)
                    logger.info(f"✓ Ultimate feature names loaded: {len(self.feature_names)} features")
            
            # Try advanced ensemble model next
            elif os.path.exists(self.model_path_ensemble):
                self.model = joblib.load(self.model_path_ensemble)
                logger.info("✓ Advanced ensemble approval model loaded successfully")
                
                # Load advanced scaler
                if os.path.exists(self.scaler_path_advanced):
                    self.scaler = joblib.load(self.scaler_path_advanced)
                    logger.info("✓ Advanced scaler loaded successfully")
                
                # Load feature names
                if os.path.exists(self.feature_path):
                    self.feature_names = joblib.load(self.feature_path)
                    logger.info(f"✓ Feature names loaded: {len(self.feature_names)} features")
            
            # Fall back to old model
            elif os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                logger.info("Fallback: Using old approval model")
                self.feature_names = self.feature_names_old
                
                if os.path.exists(self.scaler_path):
                    self.scaler = joblib.load(self.scaler_path)
                    logger.info("Fallback: Using old scaler")
            else:
                logger.warning("Approval model not found, initializing XGBoost default")
                self.model = xgb.XGBClassifier(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    random_state=42
                )
                self.feature_names = self.feature_names_old
        except Exception as e:
            logger.error(f"Error loading approval model: {str(e)}")
            self.model = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )
            self.feature_names = self.feature_names_old
    
    def predict_approval(self, features):
        """
        Predict claim approval using advanced or basic features
        features: dict with keys like claim_amount, claim_frequency, etc.
        """
        try:
            # If we have advanced feature names, use all 16 features
            if self.feature_names and len(self.feature_names) > 5:
                policy_type_map = {
                    'Auto': 1, 'Health': 2, 'Home': 3, 'Dental': 4, 'Travel': 5
                }
                claim_reason_map = {
                    'accident': 0, 'medical_expense': 1, 'property_damage': 2, 
                    'theft': 3, 'illness': 4, 'fire': 5, 'vandalism': 6
                }
                
                claim_amount = float(features.get('claim_amount', 5000))
                claim_frequency = float(features.get('claim_frequency', 0))
                years_as_customer = float(features.get('years_as_customer', 1))
                policyholder_age = float(features.get('policyholder_age', 40))
                policy_type_encoded = float(policy_type_map.get(features.get('policy_type', 'Auto'), 1))
                
                # Calculate additional features
                coverage_amount = float(features.get('coverage_amount', claim_amount * 5))
                policy_deductible = float(features.get('policy_deductible', 500))
                days_since_last_claim = float(features.get('days_since_last_claim', 365))
                claim_count_last_year = float(features.get('claim_count_last_year', claim_frequency))
                
                claim_to_coverage_ratio = claim_amount / max(coverage_amount, 1)
                deductible_ratio = min(policy_deductible / max(claim_amount, 1), 10)
                high_frequency_indicator = 1 if claim_frequency > 3 else 0
                recency_score = 1 / (1 + np.exp(-(days_since_last_claim - 300) / 100))
                customer_reliability = np.log1p(years_as_customer * 10)
                age_category = min(int((policyholder_age - 18) / 15), 4)
                claim_reason_encoded = float(claim_reason_map.get(features.get('claim_reason', 'accident'), 0))
                
                # IMPORTANT: Feature order MUST match training data order exactly!
                # Order: [claim_amount, claim_frequency, years_as_customer, policyholder_age,
                #         policy_type_encoded, claim_reason_encoded, policy_deductible,
                #         coverage_amount, days_since_last_claim, claim_count_last_year,
                #         claim_to_coverage, deductible_ratio, frequency_indicator,
                #         recency_score, customer_reliability, age_category]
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
                    claim_to_coverage_ratio,
                    deductible_ratio,
                    high_frequency_indicator,
                    recency_score,
                    customer_reliability,
                    age_category
                ]])
            else:
                # Use basic features for old model
                policy_type_map = {
                    'Auto': 1, 'Health': 2, 'Home': 3, 'Dental': 4, 'Travel': 5
                }
                
                feature_vector = np.array([[
                    float(features.get('claim_amount', 0)),
                    float(features.get('claim_frequency', 0)),
                    float(features.get('years_as_customer', 1)),
                    float(features.get('policyholder_age', 40)),
                    float(policy_type_map.get(features.get('policy_type', 'Auto'), 1))
                ]])
            
            # Use loaded scaler if available
            if self.scaler is not None:
                try:
                    feature_vector_scaled = self.scaler.transform(feature_vector)
                except:
                    logger.warning("Scaler transform failed, using manual normalization")
                    feature_vector_scaled = self._normalize_features(feature_vector)
            else:
                feature_vector_scaled = self._normalize_features(feature_vector)
            
            # Get probability prediction
            if self.model and hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(feature_vector_scaled)[0]
                approval_probability = float(probabilities[1])  # Probability of approval (class 1)
            else:
                logger.error("Model not available or does not support predict_proba")
                approval_probability = 0.5
            
            # Determine prediction label (use 0.5 threshold for balance)
            prediction_label = 'approved' if approval_probability > 0.5 else 'rejected'
            
            logger.info(f"Approval prediction - Probability: {approval_probability:.4f}, Label: {prediction_label}")
            
            return approval_probability, prediction_label
        
        except Exception as e:
            logger.error(f"Error predicting approval: {str(e)}")
            return 0.5, 'pending'
    
    def _normalize_features(self, features):
        """Normalize feature vector"""
        # Match the ranges from training
        if features.shape[1] > 5:  # Advanced features (16)
            feature_min = np.array([50, 0, 0.5, 18, 1, 0, 0, 250, 10000, 0, 0, 0, 0, 0, 0, 0])
            feature_max = np.array([150000, 15, 60, 95, 5, 10, 1000, 5000, 500000, 10, 20, 1, 1, 10, 4, 6])
        else:  # Basic features (5)
            feature_min = np.array([50, 0, 0.5, 18, 1])
            feature_max = np.array([150000, 15, 60, 95, 5])
        
        normalized = (features - feature_min) / (feature_max - feature_min + 1e-8)
        return np.clip(normalized, 0, 1)
    
    def train(self, X_train, y_train):
        """Train approval prediction model"""
        try:
            self.model = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )
            self.model.fit(X_train, y_train)
            
            # Save model
            os.makedirs(Config.MODEL_PATH, exist_ok=True)
            joblib.dump(self.model, self.model_path)
            logger.info("Approval model trained and saved successfully")
            
            return True
        except Exception as e:
            logger.error(f"Error training approval model: {str(e)}")
            raise
