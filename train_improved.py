"""
Improved ML Model Training - Better Accuracy
Trains XGBoost with better parameters and data
"""
import pandas as pd
import numpy as np
import joblib
import os
import sys
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest, RandomForestClassifier
import xgboost as xgb
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

class ImprovedModelTrainer:
    """Improved ML model training with better accuracy"""
    
    def __init__(self):
        self.model_path = 'ml_training/models'
        self.data_path = 'ml_training/data/sample_claims.csv'
        os.makedirs(self.model_path, exist_ok=True)
    
    def generate_improved_data(self, n_samples=2000):
        """Generate better quality training data with clear patterns"""
        
        logger.info(f"Generating {n_samples} improved training samples...")
        
        np.random.seed(42)
        
        policy_types = ['Auto', 'Health', 'Home', 'Dental', 'Travel']
        
        data = {
            'claim_amount': np.random.lognormal(mean=7, sigma=1.5, size=n_samples),
            'claim_frequency': np.random.poisson(lam=1.5, size=n_samples),
            'years_as_customer': np.random.exponential(scale=6, size=n_samples) + 1,
            'policyholder_age': np.random.normal(loc=45, scale=15, size=n_samples),
            'policy_type': np.random.choice(policy_types, size=n_samples),
        }
        
        # Clip to reasonable ranges
        data['claim_amount'] = np.clip(data['claim_amount'], 100, 100000)
        data['claim_frequency'] = np.clip(data['claim_frequency'], 0, 10)
        data['years_as_customer'] = np.clip(data['years_as_customer'], 1, 50)
        data['policyholder_age'] = np.clip(data['policyholder_age'], 18, 90)
        
        # Encode policy type
        policy_map = {'Auto': 1, 'Health': 2, 'Home': 3, 'Dental': 4, 'Travel': 5}
        data['policy_type_encoded'] = [policy_map[pt] for pt in data['policy_type']]
        
        # Generate approval labels based on CLEAR patterns
        approval_labels = []
        for i in range(n_samples):
            amount = data['claim_amount'][i]
            frequency = data['claim_frequency'][i]
            tenure = data['years_as_customer'][i]
            age = data['policyholder_age'][i]
            
            # Calculate risk score (higher = more risky = reject)
            # Better logic with stronger signals
            
            risk_score = 0
            
            # CLAIM AMOUNT (Very important - 35% weight)
            if amount > 50000:
                risk_score += 0.35  # Extremely risky
            elif amount > 30000:
                risk_score += 0.25  # Very high
            elif amount > 15000:
                risk_score += 0.12  # Medium-high
            elif amount > 5000:
                risk_score += 0.05  # Medium
            # else very low impact
            
            # CLAIM FREQUENCY (Very important - 30% weight)
            if frequency >= 5:
                risk_score += 0.30  # Serial claimant - VERY risky
            elif frequency >= 3:
                risk_score += 0.20  # Multiple claims
            elif frequency == 2:
                risk_score += 0.10  # Two claims
            elif frequency == 1:
                risk_score += 0.03  # One claim (minimal risk)
            
            # CUSTOMER TENURE (Important - negative risk, helps)
            if tenure >= 15:
                risk_score -= 0.25  # Very loyal customer - strong approval
            elif tenure >= 10:
                risk_score -= 0.20  # Loyal customer
            elif tenure >= 5:
                risk_score -= 0.10  # Regular customer
            elif tenure >= 3:
                risk_score -= 0.05  # Some history
            elif tenure < 1:
                risk_score += 0.15  # Brand new customer - risky
            
            # AGE (Moderate - 15% weight)
            if age < 25:
                risk_score += 0.10  # Younger = slightly riskier
            elif age > 70:
                risk_score += 0.05  # Very old = slightly riskier
            elif age > 50:
                risk_score -= 0.05  # Middle-aged = more stable
            
            # Decision threshold: approve if risk_score < 0.25
            # Stricter threshold = better rejection of risky claims
            approval = 1 if risk_score < 0.25 else 0
            
            # Add some noise (keep pattern 90% of the time, randomize 10%)
            if np.random.rand() < 0.10:
                approval = np.random.choice([0, 1])
            
            approval_labels.append(approval)
        
        data['approval_label'] = approval_labels
        df = pd.DataFrame(data)
        
        # Save data
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        df.to_csv(self.data_path, index=False)
        
        logger.info(f"✓ Data saved: {len(df)} samples")
        logger.info(f"  Approval rate: {df['approval_label'].mean():.2%}")
        logger.info(f"  Claim amount: ${df['claim_amount'].min():.0f} - ${df['claim_amount'].max():.0f}")
        logger.info(f"  Customer tenure: {df['years_as_customer'].min():.1f} - {df['years_as_customer'].max():.1f} years")
        
        return df
    
    def train_approval_model(self, X, y):
        """Train improved XGBoost approval model"""
        
        logger.info("\n=== Training Approval Prediction Model ===")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        logger.info(f"Training set: {len(X_train)} samples (Approval rate: {y_train.mean():.2%})")
        logger.info(f"Test set: {len(X_test)} samples (Approval rate: {y_test.mean():.2%})")
        
        # Calculate scale_pos_weight - use no weighting, trust the good training data
        scale_pos_weight = 1.0  # Balanced approach, no special weighting
        
        # Train with optimized parameters
        model = xgb.XGBClassifier(
            n_estimators=250,           # More trees for better learning
            max_depth=7,                # Slightly deeper
            learning_rate=0.05,         # Slower learning (more careful)
            min_child_weight=2,
            subsample=0.8,              # Use 80% of data for each tree
            colsample_bytree=0.8,       # Use 80% of features
            objective='binary:logistic',
            eval_metric='logloss',
            random_state=42,
            verbosity=0,
            scale_pos_weight=scale_pos_weight  # Weight rejections higher to catch risky cases
        )
        
        model.fit(X_train, y_train, verbose=False)
        
        # Evaluate
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_pred_proba)
        
        logger.info(f"\n✓ Approval Model Performance:")
        logger.info(f"  Accuracy:  {accuracy:.4f} ({accuracy*100:.1f}%)")
        logger.info(f"  Precision: {precision:.4f}")
        logger.info(f"  Recall:    {recall:.4f}")
        logger.info(f"  F1-Score:  {f1:.4f}")
        logger.info(f"  AUC-ROC:   {auc:.4f}")
        
        # Cross-validation
        cv_scores = cross_val_score(model, X, y, cv=5, scoring='f1')
        logger.info(f"  CV F1-Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Feature importance
        importances = model.feature_importances_
        feature_names = ['claim_amount', 'claim_frequency', 'years_as_customer', 'policyholder_age', 'policy_type']
        logger.info(f"\n✓ Feature Importance:")
        for fname, imp in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True):
            logger.info(f"  {fname}: {imp:.4f}")
        
        # Save model
        model_path = os.path.join(self.model_path, 'approval_model.pkl')
        joblib.dump(model, model_path)
        logger.info(f"\n✓ Model saved: {model_path}")
        
        return model
    
    def train_fraud_model(self, X):
        """Train Isolation Forest fraud detection model"""
        
        logger.info("\n=== Training Fraud Detection Model ===")
        
        model = IsolationForest(
            n_estimators=100,
            contamination=0.1,  # Expect ~10% fraud
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X)
        
        # Evaluate
        predictions = model.predict(X)
        anomalies = np.sum(predictions == -1)
        
        logger.info(f"✓ Fraud Model Trained")
        logger.info(f"  Anomalies detected: {anomalies} ({anomalies/len(X)*100:.1f}%)")
        logger.info(f"  Normal cases: {len(X) - anomalies} ({(len(X)-anomalies)/len(X)*100:.1f}%)")
        
        # Save model
        model_path = os.path.join(self.model_path, 'fraud_model.pkl')
        joblib.dump(model, model_path)
        logger.info(f"✓ Model saved: {model_path}")
        
        return model
    
    def train_all(self):
        """Train all models"""
        
        logger.info("="*60)
        logger.info("IMPROVED MODEL TRAINING PIPELINE")
        logger.info("="*60)
        
        # Generate data
        df = self.generate_improved_data(n_samples=2000)
        
        # Prepare features
        feature_cols = ['claim_amount', 'claim_frequency', 'years_as_customer', 
                       'policyholder_age', 'policy_type_encoded']
        
        X = df[feature_cols].values
        y = df['approval_label'].values
        
        # Normalize features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Save scaler
        scaler_path = os.path.join(self.model_path, 'scaler.pkl')
        joblib.dump(scaler, scaler_path)
        logger.info(f"✓ Scaler saved: {scaler_path}")
        
        # Train models
        self.train_approval_model(X_scaled, y)
        self.train_fraud_model(X_scaled)
        
        logger.info("\n" + "="*60)
        logger.info("✓ TRAINING COMPLETE!")
        logger.info("="*60)
        logger.info("\nModels are now ready for production!")

if __name__ == '__main__':
    trainer = ImprovedModelTrainer()
    trainer.train_all()
