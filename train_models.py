"""
Train ML models for insurance claims prediction
"""
import pandas as pd
import numpy as np
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
import xgboost as xgb
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import roc_auc_score, confusion_matrix
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelTrainer:
    """Train and save ML models"""
    
    def __init__(self, data_path='ml_training/data/sample_claims.csv'):
        self.data_path = data_path
        self.model_path = 'ml_training/models'
        os.makedirs(self.model_path, exist_ok=True)
        
        # Load data
        self.df = pd.read_csv(data_path)
        logger.info(f"Data loaded from {data_path}")
    
    def prepare_data(self):
        """Prepare data for training"""
        
        # Features for modeling
        feature_cols = ['claim_amount', 'claim_frequency', 'years_as_customer', 
                       'policyholder_age', 'policy_type_encoded']
        
        X = self.df[feature_cols].values
        y = self.df['approval_label'].values
        
        # Normalize features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        logger.info(f"Data prepared: {X_scaled.shape[0]} samples, {X_scaled.shape[1]} features")
        
        return X_scaled, y, scaler
    
    def train_approval_model(self, X, y):
        """Train XGBoost approval prediction model"""
        
        logger.info("Training approval prediction model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train XGBoost
        model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            objective='binary:logistic',
            random_state=42,
            verbosity=0
        )
        
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_pred_proba)
        
        logger.info(f"Approval Model Performance:")
        logger.info(f"  Accuracy: {accuracy:.4f}")
        logger.info(f"  Precision: {precision:.4f}")
        logger.info(f"  Recall: {recall:.4f}")
        logger.info(f"  F1-Score: {f1:.4f}")
        logger.info(f"  AUC-ROC: {auc:.4f}")
        
        # Save model
        model_path = os.path.join(self.model_path, 'approval_model.pkl')
        joblib.dump(model, model_path)
        logger.info(f"Approval model saved to {model_path}")
        
        return model, {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'auc_score': auc
        }
    
    def train_fraud_detector(self, X, y):
        """Train Isolation Forest fraud detection model"""
        
        logger.info("Training fraud detection model...")
        
        # Train Isolation Forest (unsupervised)
        model = IsolationForest(
            contamination=0.1,
            random_state=42,
            n_estimators=100
        )
        
        model.fit(X)
        
        # Get anomaly scores
        anomaly_labels = model.predict(X)  # -1 for outliers, 1 for normal
        anomaly_scores = model.score_samples(X)
        
        logger.info(f"Fraud Detector Model:")
        logger.info(f"  Total samples: {len(X)}")
        logger.info(f"  Anomalies detected: {sum(anomaly_labels == -1)}")
        logger.info(f"  Normal samples: {sum(anomaly_labels == 1)}")
        logger.info(f"  Mean anomaly score: {anomaly_scores.mean():.4f}")
        
        # Save model
        model_path = os.path.join(self.model_path, 'fraud_detector.pkl')
        joblib.dump(model, model_path)
        logger.info(f"Fraud detector model saved to {model_path}")
        
        return model, {
            'anomalies_detected': sum(anomaly_labels == -1),
            'normal_samples': sum(anomaly_labels == 1)
        }
    
    def save_scaler(self, scaler):
        """Save scaler for inference"""
        scaler_path = os.path.join(self.model_path, 'scaler.pkl')
        joblib.dump(scaler, scaler_path)
        logger.info(f"Scaler saved to {scaler_path}")
    
    def train(self):
        """Train all models"""
        
        logger.info("=" * 50)
        logger.info("Starting model training pipeline...")
        logger.info("=" * 50)
        
        # Prepare data
        X, y, scaler = self.prepare_data()
        
        # Train models
        approval_model, approval_metrics = self.train_approval_model(X, y)
        fraud_model, fraud_metrics = self.train_fraud_detector(X, y)
        
        # Save scaler
        self.save_scaler(scaler)
        
        logger.info("=" * 50)
        logger.info("Model training completed successfully!")
        logger.info("=" * 50)
        
        return {
            'approval_metrics': approval_metrics,
            'fraud_metrics': fraud_metrics,
            'models_path': self.model_path
        }

def main():
    """Main training function"""
    
    try:
        # Generate data if doesn't exist
        data_file = 'ml_training/data/sample_claims.csv'
        if not os.path.exists(data_file):
            logger.info("Data file not found. Generating synthetic data...")
            from generate_data import generate_csv
            generate_csv(data_file)
        
        # Train models
        trainer = ModelTrainer(data_file)
        results = trainer.train()
        
        logger.info(f"\nResults saved to: {results['models_path']}")
        
    except Exception as e:
        logger.error(f"Training failed: {str(e)}")
        raise

if __name__ == '__main__':
    main()
