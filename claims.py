import logging
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from datetime import datetime
from app.database.db_connection import db
from app.models.claim_model import Claim
from app.models.fraud_model import FraudDetector, ClaimApprovalPredictor
from app.models.shap_explainer import ExplainerEngine
from app.utils.validators import Validators
from app.utils.explainer import ResponseFormatter, AuditLogger

claims_bp = Blueprint('claims', __name__, url_prefix='/api/claims')
logger = logging.getLogger(__name__)

# Initialize ML models
fraud_detector = FraudDetector()
approval_predictor = ClaimApprovalPredictor()
explainer_engine = ExplainerEngine()

@claims_bp.route('', methods=['POST'])
@jwt_required()
def submit_claim():
    """Submit new claim"""
    try:
        # Get user from JWT
        claims_jwt = get_jwt()
        user_id = claims_jwt.get('sub')
        
        if not user_id:
            return ResponseFormatter.error_response("User not authenticated", None, 401)
        
        data = request.get_json()
        
        if not data:
            return ResponseFormatter.error_response("No data provided", None, 400)
        
        # Sanitize all input data FIRST before validation
        data_sanitized = {}
        for key, value in data.items():
            if isinstance(value, str):
                # Strip whitespace and remove special characters
                data_sanitized[key] = Validators.sanitize_input(value.strip())
            else:
                data_sanitized[key] = value
        
        # Validate claim data (now with sanitized data)
        is_valid, errors = Validators.validate_claim_data(data_sanitized)
        if not is_valid:
            logger.warning(f"Claim validation failed for user {user_id}")
            logger.warning(f"Received data: {data}")
            logger.warning(f"Sanitized data: {data_sanitized}")
            logger.warning(f"Validation errors: {errors}")
            return ResponseFormatter.error_response("Validation failed", errors, 400)
        
        # Extract and sanitize data
        policy_number = data_sanitized.get('policy_number')
        claim_amount = float(data_sanitized.get('claim_amount'))
        claim_reason = data_sanitized.get('claim_reason')
        claim_description = data_sanitized.get('claim_description', '')
        claim_date = data_sanitized.get('claim_date')
        policy_type = data_sanitized.get('policy_type', 'Auto')
        policyholder_age = int(data_sanitized.get('policyholder_age', 40))
        claim_frequency = int(data_sanitized.get('claim_frequency', 0))
        years_as_customer = int(data_sanitized.get('years_as_customer', 1))
        
        logger.info(f"Processing claim for user {user_id}: policy={policy_number}, amount={claim_amount}, reason={claim_reason}")
        
        # Create claim
        claim_id = Claim.create(
            user_id=user_id,
            policy_number=policy_number,
            claim_amount=claim_amount,
            claim_reason=claim_reason,
            claim_description=claim_description,
            claim_date=claim_date,
            policy_type=policy_type,
            policyholder_age=policyholder_age,
            claim_frequency=claim_frequency,
            years_as_customer=years_as_customer
        )
        
        # Get claim details
        claim = Claim.get_by_id(claim_id)
        
        # Log audit
        AuditLogger.log_action(
            claim_id=claim_id,
            user_id=user_id,
            action=f"Claim submitted - {claim_reason}",
            action_type='view',
            new_status='pending',
            reason='Customer submission'
        )
        
        logger.info(f"Claim {claim_id} submitted by user {user_id}")
        
        return ResponseFormatter.success_response(
            claim,
            "Claim submitted successfully",
            201
        )
    
    except ValueError as e:
        logger.error(f"Value error in claim submission: {str(e)}")
        return ResponseFormatter.error_response("Invalid data format", str(e), 400)
    except Exception as e:
        logger.error(f"Claim submission error: {str(e)}")
        return ResponseFormatter.error_response("Failed to submit claim", str(e), 500)


@claims_bp.route('/<int:claim_id>', methods=['GET'])
@jwt_required()
def get_claim(claim_id):
    """Get claim details"""
    try:
        # Get user from JWT
        claims_jwt = get_jwt()
        user_id = claims_jwt.get('sub')
        role = claims_jwt.get('role', 'customer')
        
        claim = Claim.get_by_id(claim_id)
        
        if not claim:
            return ResponseFormatter.error_response("Claim not found", None, 404)
        
        # Check authorization - user can only see their own claims, unless admin/underwriter
        if role == 'customer' and claim['user_id'] != user_id:
            return ResponseFormatter.error_response(
                "Unauthorized to view this claim",
                None,
                403
            )
        
        # Get prediction if exists
        prediction_query = "SELECT * FROM predictions WHERE claim_id = %s"
        prediction = db.execute_single(prediction_query, (claim_id,))
        
        # Get explanation if exists
        explanation = None
        if prediction:
            explanation = ExplainerEngine().get_explanation(prediction['prediction_id'])
        
        response_data = {
            'claim': claim,
            'prediction': prediction,
            'explanation': explanation
        }
        
        # Log audit
        AuditLogger.log_action(
            claim_id=claim_id,
            user_id=user_id,
            action='Claim viewed',
            action_type='view',
            ip_address=request.remote_addr
        )
        
        return ResponseFormatter.success_response(response_data, "Claim retrieved", 200)
    
    except Exception as e:
        logger.error(f"Claim retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve claim", str(e), 500)


@claims_bp.route('/user/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user_claims(user_id):
    """Get all claims for user"""
    try:
        # Get current user from JWT
        claims_jwt = get_jwt()
        current_user_id = claims_jwt.get('sub')
        role = claims_jwt.get('role', 'customer')
        
        # Check authorization - only customers can see their own, admins/underwriters can see all
        if role == 'customer' and user_id != current_user_id:
            return ResponseFormatter.error_response(
                "Unauthorized to view these claims",
                None,
                403
            )
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        offset = (page - 1) * per_page
        
        claims = Claim.get_by_user(user_id, limit=per_page, offset=offset)
        
        if claims is None:
            claims = []
        
        return ResponseFormatter.success_response(
            claims,
            "User claims retrieved successfully",
            200
        )
    
    except Exception as e:
        logger.error(f"User claims retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve claims", str(e), 500)


@claims_bp.route('/predict/<int:claim_id>', methods=['POST'])
@jwt_required()
def predict_claim(claim_id):
    """Run prediction on claim"""
    try:
        # Get user from JWT
        claims_jwt = get_jwt()
        user_id = claims_jwt.get('sub')
        
        # Get claim
        claim = Claim.get_by_id(claim_id)
        if not claim:
            return ResponseFormatter.error_response("Claim not found", None, 404)
        
        # Check if prediction already exists
        prediction_query = "SELECT * FROM predictions WHERE claim_id = %s"
        existing_prediction = db.execute_single(prediction_query, (claim_id,))
        
        if existing_prediction:
            return ResponseFormatter.error_response(
                "Prediction already exists for this claim",
                None,
                409
            )
        
        # Prepare features (convert Decimal to float)
        features = {
            'claim_amount': float(claim['claim_amount']),
            'claim_frequency': int(claim['claim_frequency']),
            'years_as_customer': int(claim['years_as_customer']),
            'policyholder_age': int(claim['policyholder_age']),
            'policy_type': claim['policy_type']
        }
        
        # Get predictions
        approval_probability, approval_label = approval_predictor.predict_approval(features)
        fraud_risk_score, fraud_risk_label = fraud_detector.predict_fraud_risk(features)
        
        # Calculate confidence score
        if approval_label == 'approved':
            confidence_score = approval_probability
        else:
            confidence_score = 1.0 - approval_probability
        
        # Store prediction
        from app.config import Config
        prediction_insert = """
        INSERT INTO predictions 
        (claim_id, model_version, approval_probability, prediction_label, 
         fraud_risk_score, fraud_risk_label, confidence_score, model_accuracy)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        prediction_id = db.execute_insert(prediction_insert, (
            claim_id,
            Config.MODEL_VERSION,
            approval_probability,
            approval_label,
            fraud_risk_score,
            fraud_risk_label,
            confidence_score,
            0.92  # Model accuracy from training
        ))
        
        # Generate explanation
        explanation = explainer_engine.generate_explanation(
            prediction_id,
            features,
            approval_probability,
            fraud_risk_score
        )
        
        # Update claim status if approved
        if approval_label == 'approved' and fraud_risk_score < 0.5:
            Claim.update_status(claim_id, 'approved')
            status_change = 'pending -> approved'
        elif fraud_risk_score >= 0.6:
            status_change = 'pending -> under_review (fraud suspected)'
        else:
            status_change = 'pending -> under_review'
        
        # Log audit
        AuditLogger.log_action(
            claim_id=claim_id,
            user_id=user_id,
            action=f'Prediction generated - {approval_label}',
            action_type='update',
            reason=f'Approval: {approval_probability:.2%}, Fraud Risk: {fraud_risk_score:.2%}'
        )
        
        logger.info(f"Prediction generated for claim {claim_id}")
        
        return ResponseFormatter.success_response(
            {
                'prediction_id': prediction_id,
                'approval_probability': approval_probability,
                'approval_label': approval_label,
                'fraud_risk_score': fraud_risk_score,
                'fraud_risk_label': fraud_risk_label,
                'confidence_score': confidence_score,
                'explanation': explanation
            },
            "Prediction completed",
            200
        )
    
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return ResponseFormatter.error_response("Failed to generate prediction", str(e), 500)


@claims_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_statistics(current_user_id):
    """Get claim statistics"""
    try:
        # Check authorization - only admin/underwriter can access
        claims_jwt = get_jwt()
        role = claims_jwt.get('role')
        
        if role not in ['admin', 'underwriter']:
            return ResponseFormatter.error_response(
                "Unauthorized to access statistics",
                None,
                403
            )
        
        stats = Claim.get_statistics()
        
        return ResponseFormatter.success_response(stats, "Statistics retrieved", 200)
    
    except Exception as e:
        logger.error(f"Statistics retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve statistics", str(e), 500)
