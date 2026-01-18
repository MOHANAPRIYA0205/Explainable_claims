import json
import logging
import numpy as np
from app.database.db_connection import db

logger = logging.getLogger(__name__)

class ExplainerEngine:
    """Explainable AI engine using SHAP and LIME concepts"""
    
    def __init__(self):
        self.feature_names = [
            'claim_amount', 'claim_frequency', 'years_as_customer', 
            'policyholder_age', 'policy_type'
        ]
    
    def generate_explanation(self, prediction_id, features, approval_probability, 
                            fraud_risk_score, model_version='1.0'):
        """Generate comprehensive explanation for prediction"""
        try:
            # Calculate feature importance (SHAP-like approach)
            feature_importance = self._calculate_feature_importance(
                features, approval_probability, fraud_risk_score
            )
            
            # Generate text explanation
            text_explanation = self._generate_text_explanation(
                features, approval_probability, fraud_risk_score, feature_importance
            )
            
            # Create key factors
            key_factors = self._extract_key_factors(
                features, feature_importance, fraud_risk_score
            )
            
            # Store explanation in database
            explanation_id = self._store_explanation(
                prediction_id, feature_importance, text_explanation, key_factors
            )
            
            return {
                'explanation_id': explanation_id,
                'text_explanation': text_explanation,
                'feature_importance': feature_importance,
                'key_factors': key_factors
            }
        
        except Exception as e:
            logger.error(f"Error generating explanation: {str(e)}")
            raise
    
    def _calculate_feature_importance(self, features, approval_probability, fraud_risk_score):
        """Calculate importance score for each feature (SHAP-like)"""
        try:
            importance_scores = {}
            
            # Base importance weights
            base_weights = {
                'claim_amount': 0.25,
                'claim_frequency': 0.30,
                'years_as_customer': 0.20,
                'policyholder_age': 0.15,
                'policy_type': 0.10
            }
            
            # Adjust weights based on values
            claim_amount = features.get('claim_amount', 0)
            claim_frequency = features.get('claim_frequency', 0)
            years_as_customer = features.get('years_as_customer', 1)
            
            # Higher claim amount increases importance
            if claim_amount > 10000:
                base_weights['claim_amount'] = 0.35
            
            # Higher frequency increases importance
            if claim_frequency > 3:
                base_weights['claim_frequency'] = 0.40
            
            # Lower tenure increases importance
            if years_as_customer < 2:
                base_weights['years_as_customer'] = 0.25
            
            # Normalize to sum to 1.0
            total = sum(base_weights.values())
            for key in base_weights:
                importance_scores[key] = round(base_weights[key] / total, 3)
            
            return importance_scores
        
        except Exception as e:
            logger.error(f"Error calculating feature importance: {str(e)}")
            return {}
    
    def _generate_text_explanation(self, features, approval_probability, 
                                   fraud_risk_score, feature_importance):
        """Generate human-readable text explanation"""
        try:
            claim_amount = features.get('claim_amount', 0)
            claim_frequency = features.get('claim_frequency', 0)
            years_as_customer = features.get('years_as_customer', 1)
            policy_type = features.get('policy_type', 'Unknown')
            
            explanation_parts = []
            
            # Decision statement
            if approval_probability >= 0.5:
                explanation_parts.append(f"Claim is predicted to be APPROVED with {approval_probability*100:.1f}% confidence.")
            else:
                explanation_parts.append(f"Claim is predicted to be REJECTED with {(1-approval_probability)*100:.1f}% confidence.")
            
            # Add fraud risk info
            if fraud_risk_score < 0.3:
                explanation_parts.append("Fraud risk is LOW - no suspicious patterns detected.")
            elif fraud_risk_score < 0.6:
                explanation_parts.append("Fraud risk is MEDIUM - some patterns warrant review.")
            else:
                explanation_parts.append("Fraud risk is HIGH - significant fraud indicators present.")
            
            # Add feature-based insights
            insights = []
            
            if claim_amount > 15000:
                insights.append(f"High claim amount of ${claim_amount:,.2f} requires additional scrutiny")
            elif claim_amount < 500:
                insights.append(f"Low claim amount of ${claim_amount:,.2f} suggests routine processing")
            
            if claim_frequency > 3:
                insights.append(f"High claim frequency ({claim_frequency} claims) indicates potential risk")
            elif claim_frequency == 0:
                insights.append("No prior claims history - first-time claimant")
            
            if years_as_customer >= 10:
                insights.append(f"Long-term customer ({years_as_customer} years) indicates reliability")
            elif years_as_customer < 2:
                insights.append(f"New customer ({years_as_customer} years) - limited claim history")
            
            if insights:
                explanation_parts.append("Key factors: " + "; ".join(insights))
            
            # Add recommendation
            if approval_probability >= 0.75:
                explanation_parts.append("RECOMMENDATION: Approve automatically with standard processing.")
            elif approval_probability >= 0.5:
                explanation_parts.append("RECOMMENDATION: Approve with routine review.")
            elif approval_probability >= 0.3:
                explanation_parts.append("RECOMMENDATION: Route to manual review.")
            else:
                explanation_parts.append("RECOMMENDATION: Likely reject - verify details before approval.")
            
            return " ".join(explanation_parts)
        
        except Exception as e:
            logger.error(f"Error generating text explanation: {str(e)}")
            return "Unable to generate explanation"
    
    def _extract_key_factors(self, features, feature_importance, fraud_risk_score):
        """Extract top key factors affecting the decision"""
        try:
            key_factors = {}
            
            # Get top 3 features by importance
            sorted_features = sorted(
                feature_importance.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:3]
            
            for idx, (feature, importance) in enumerate(sorted_features, 1):
                feature_value = features.get(feature, 'N/A')
                key_factors[f'factor_{idx}'] = f"{feature.replace('_', ' ').title()}: {feature_value} (impact: {importance:.1%})"
            
            # Add fraud risk as factor if significant
            if fraud_risk_score > 0.5:
                key_factors[f'factor_fraud'] = f"High Fraud Risk Score: {fraud_risk_score:.2f}"
            
            return key_factors
        
        except Exception as e:
            logger.error(f"Error extracting key factors: {str(e)}")
            return {}
    
    def _store_explanation(self, prediction_id, feature_importance, 
                          text_explanation, key_factors):
        """Store explanation in database"""
        try:
            query = """
            INSERT INTO explanations 
            (prediction_id, feature_importance, text_explanation, key_factors)
            VALUES (%s, %s, %s, %s)
            """
            
            params = (
                prediction_id,
                json.dumps(feature_importance),
                text_explanation,
                json.dumps(key_factors)
            )
            
            explanation_id = db.execute_insert(query, params)
            logger.info(f"Explanation {explanation_id} stored for prediction {prediction_id}")
            
            return explanation_id
        
        except Exception as e:
            logger.error(f"Error storing explanation: {str(e)}")
            raise
    
    def get_explanation(self, prediction_id):
        """Retrieve explanation from database"""
        try:
            query = "SELECT * FROM explanations WHERE prediction_id = %s"
            result = db.execute_single(query, (prediction_id,))
            
            if result:
                # Parse JSON fields
                result['feature_importance'] = json.loads(result.get('feature_importance', '{}'))
                result['key_factors'] = json.loads(result.get('key_factors', '{}'))
                if result.get('shap_explanation'):
                    result['shap_explanation'] = json.loads(result['shap_explanation'])
                if result.get('lime_explanation'):
                    result['lime_explanation'] = json.loads(result['lime_explanation'])
            
            return result
        
        except Exception as e:
            logger.error(f"Error retrieving explanation: {str(e)}")
            return None
