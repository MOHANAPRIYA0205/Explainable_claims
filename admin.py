import logging
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt
from app.database.db_connection import db
from app.models.claim_model import Claim
from app.utils.explainer import ResponseFormatter, AuditLogger, JWTAuth

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')
logger = logging.getLogger(__name__)

@admin_bp.route('/claims', methods=['GET'])
@JWTAuth.admin_required
def get_all_claims(current_user_id):
    """Get all claims for admin dashboard"""
    try:
        status = request.args.get('status')
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        offset = (page - 1) * per_page
        
        claims = Claim.get_all(status=status, limit=per_page, offset=offset)
        
        # Get count
        if status:
            count_query = "SELECT COUNT(*) as count FROM claims WHERE claim_status = %s"
            count_result = db.execute_single(count_query, (status,))
        else:
            count_query = "SELECT COUNT(*) as count FROM claims"
            count_result = db.execute_single(count_query)
        
        total = count_result.get('count', 0) if count_result else 0
        
        return ResponseFormatter.paginated_response(
            claims, total, page, per_page, "Claims retrieved"
        )
    
    except Exception as e:
        logger.error(f"Admin claims retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve claims", str(e), 500)


@admin_bp.route('/claims/<int:claim_id>/review', methods=['POST'])
@JWTAuth.underwriter_required
def review_claim(current_user_id, claim_id):
    """Review and approve/reject claim"""
    try:
        data = request.get_json()
        
        action = data.get('action')  # 'approve' or 'reject'
        reason = data.get('reason', '')
        
        if action not in ['approve', 'reject']:
            return ResponseFormatter.error_response(
                "Invalid action. Must be 'approve' or 'reject'",
                None,
                400
            )
        
        # Get claim
        claim = Claim.get_by_id(claim_id)
        if not claim:
            return ResponseFormatter.error_response("Claim not found", None, 404)
        
        old_status = claim['claim_status']
        new_status = 'approved' if action == 'approve' else 'rejected'
        
        # Update status
        Claim.update_status(claim_id, new_status)
        
        # Log audit
        AuditLogger.log_action(
            claim_id=claim_id,
            user_id=current_user_id,
            action=f'Claim {action}ed by underwriter',
            action_type=action,
            previous_status=old_status,
            new_status=new_status,
            reason=reason,
            ip_address=request.remote_addr
        )
        
        logger.info(f"Claim {claim_id} {action}ed by user {current_user_id}")
        
        return ResponseFormatter.success_response(
            {'claim_id': claim_id, 'new_status': new_status},
            f"Claim {action}ed successfully",
            200
        )
    
    except Exception as e:
        logger.error(f"Claim review error: {str(e)}")
        return ResponseFormatter.error_response("Failed to review claim", str(e), 500)


@admin_bp.route('/claims/<int:claim_id>/override', methods=['POST'])
@JWTAuth.admin_required
def override_decision(current_user_id, claim_id):
    """Admin override of automatic decision"""
    try:
        data = request.get_json()
        
        new_status = data.get('status')
        reason = data.get('reason', '')
        
        if new_status not in ['approved', 'rejected']:
            return ResponseFormatter.error_response(
                "Invalid status. Must be 'approved' or 'rejected'",
                None,
                400
            )
        
        # Get claim
        claim = Claim.get_by_id(claim_id)
        if not claim:
            return ResponseFormatter.error_response("Claim not found", None, 404)
        
        old_status = claim['claim_status']
        
        # Update status
        Claim.update_status(claim_id, new_status)
        
        # Log audit with override flag
        AuditLogger.log_action(
            claim_id=claim_id,
            user_id=current_user_id,
            action='Admin override decision',
            action_type='override',
            previous_status=old_status,
            new_status=new_status,
            reason=reason,
            ip_address=request.remote_addr
        )
        
        logger.info(f"Claim {claim_id} overridden by admin {current_user_id}")
        
        return ResponseFormatter.success_response(
            {'claim_id': claim_id, 'new_status': new_status},
            "Decision overridden successfully",
            200
        )
    
    except Exception as e:
        logger.error(f"Override error: {str(e)}")
        return ResponseFormatter.error_response("Failed to override decision", str(e), 500)


@admin_bp.route('/dashboard/statistics', methods=['GET'])
@JWTAuth.admin_required
def dashboard_statistics(current_user_id):
    """Get dashboard statistics"""
    try:
        stats = Claim.get_statistics()
        
        # Get fraud statistics
        fraud_query = """
        SELECT 
            SUM(CASE WHEN fraud_risk_label = 'high' THEN 1 ELSE 0 END) as high_risk_count,
            SUM(CASE WHEN fraud_risk_label = 'medium' THEN 1 ELSE 0 END) as medium_risk_count,
            SUM(CASE WHEN fraud_risk_label = 'low' THEN 1 ELSE 0 END) as low_risk_count
        FROM predictions
        """
        fraud_stats = db.execute_single(fraud_query)
        
        # Get model accuracy
        model_query = """
        SELECT accuracy, precision, recall, f1_score, auc_score 
        FROM model_metrics 
        WHERE is_active = TRUE 
        LIMIT 1
        """
        model_metrics = db.execute_single(model_query)
        
        return ResponseFormatter.success_response(
            {
                'claim_statistics': stats,
                'fraud_statistics': fraud_stats,
                'model_metrics': model_metrics
            },
            "Dashboard statistics retrieved",
            200
        )
    
    except Exception as e:
        logger.error(f"Dashboard statistics error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve statistics", str(e), 500)


@admin_bp.route('/audit-logs', methods=['GET'])
@JWTAuth.admin_required
def get_audit_logs(current_user_id):
    """Get audit logs"""
    try:
        claim_id = request.args.get('claim_id', type=int)
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 50, type=int)
        offset = (page - 1) * per_page
        
        logs = AuditLogger.get_audit_logs(
            claim_id=claim_id,
            limit=per_page,
            offset=offset
        )
        
        return ResponseFormatter.success_response(logs, "Audit logs retrieved", 200)
    
    except Exception as e:
        logger.error(f"Audit logs retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve audit logs", str(e), 500)


@admin_bp.route('/fraud-alerts', methods=['GET'])
@JWTAuth.admin_required
def get_fraud_alerts(current_user_id):
    """Get high fraud risk claims"""
    try:
        # Get claims with high fraud risk that haven't been reviewed
        query = """
        SELECT c.*, p.fraud_risk_score, p.fraud_risk_label
        FROM claims c
        JOIN predictions p ON c.claim_id = p.claim_id
        WHERE p.fraud_risk_label = 'high'
        AND c.claim_status = 'pending'
        ORDER BY p.fraud_risk_score DESC
        """
        
        alerts = db.execute_query(query)
        
        return ResponseFormatter.success_response(
            alerts,
            "Fraud alerts retrieved",
            200
        )
    
    except Exception as e:
        logger.error(f"Fraud alerts retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve fraud alerts", str(e), 500)


@admin_bp.route('/model-metrics', methods=['GET'])
@JWTAuth.admin_required
def get_model_metrics(current_user_id):
    """Get model performance metrics"""
    try:
        query = """
        SELECT * FROM model_metrics 
        ORDER BY training_date DESC 
        LIMIT 10
        """
        
        metrics = db.execute_query(query)
        
        return ResponseFormatter.success_response(
            metrics,
            "Model metrics retrieved",
            200
        )
    
    except Exception as e:
        logger.error(f"Model metrics retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve model metrics", str(e), 500)
