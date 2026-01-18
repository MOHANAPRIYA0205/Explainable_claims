import logging
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt
from flask import jsonify

logger = logging.getLogger(__name__)

class JWTAuth:
    """JWT Authentication utilities"""
    
    @staticmethod
    def token_required(fn):
        """Decorator to require valid JWT token"""
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                current_user_id = get_jwt_identity()
                return fn(current_user_id, *args, **kwargs)
            except Exception as e:
                logger.error(f"JWT verification failed: {str(e)}")
                return jsonify({'error': 'Unauthorized', 'message': 'Invalid or missing token'}), 401
        return wrapper
    
    @staticmethod
    def admin_required(fn):
        """Decorator to require admin role"""
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()
                role = claims.get('role')
                
                if role != 'admin':
                    logger.warning(f"Admin access denied for role: {role}")
                    return jsonify({'error': 'Forbidden', 'message': 'Admin access required'}), 403
                
                current_user_id = get_jwt_identity()
                return fn(current_user_id, *args, **kwargs)
            except Exception as e:
                logger.error(f"Admin verification failed: {str(e)}")
                return jsonify({'error': 'Unauthorized', 'message': 'Invalid or missing token'}), 401
        return wrapper
    
    @staticmethod
    def underwriter_required(fn):
        """Decorator to require underwriter role"""
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                claims = get_jwt()
                role = claims.get('role')
                
                if role not in ['underwriter', 'admin']:
                    logger.warning(f"Underwriter access denied for role: {role}")
                    return jsonify({'error': 'Forbidden', 'message': 'Underwriter access required'}), 403
                
                current_user_id = get_jwt_identity()
                return fn(current_user_id, *args, **kwargs)
            except Exception as e:
                logger.error(f"Underwriter verification failed: {str(e)}")
                return jsonify({'error': 'Unauthorized', 'message': 'Invalid or missing token'}), 401
        return wrapper


class AuditLogger:
    """Audit logging utilities"""
    
    @staticmethod
    def log_action(claim_id, user_id, action, action_type, previous_status=None, 
                   new_status=None, reason=None, ip_address=None):
        """Log user action for audit trail"""
        from app.database.db_connection import db
        
        try:
            query = """
            INSERT INTO audit_logs 
            (claim_id, user_id, action, action_type, previous_status, new_status, reason, ip_address)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            params = (claim_id, user_id, action, action_type, previous_status, 
                     new_status, reason, ip_address)
            
            db.execute_insert(query, params)
            logger.info(f"Audit logged: {action} for claim {claim_id} by user {user_id}")
            
            return True
        except Exception as e:
            logger.error(f"Error logging audit: {str(e)}")
            return False
    
    @staticmethod
    def get_audit_logs(claim_id=None, user_id=None, limit=100, offset=0):
        """Retrieve audit logs"""
        from app.database.db_connection import db
        
        try:
            if claim_id:
                query = """
                SELECT * FROM audit_logs 
                WHERE claim_id = %s 
                ORDER BY timestamp DESC 
                LIMIT %s OFFSET %s
                """
                params = (claim_id, limit, offset)
            elif user_id:
                query = """
                SELECT * FROM audit_logs 
                WHERE user_id = %s 
                ORDER BY timestamp DESC 
                LIMIT %s OFFSET %s
                """
                params = (user_id, limit, offset)
            else:
                query = """
                SELECT * FROM audit_logs 
                ORDER BY timestamp DESC 
                LIMIT %s OFFSET %s
                """
                params = (limit, offset)
            
            results = db.execute_query(query, params)
            return results
        except Exception as e:
            logger.error(f"Error retrieving audit logs: {str(e)}")
            return []


class ResponseFormatter:
    """API response formatting utilities"""
    
    @staticmethod
    def success_response(data, message="Success", status_code=200):
        """Format success response"""
        return jsonify({
            'success': True,
            'message': message,
            'data': data
        }), status_code
    
    @staticmethod
    def error_response(message, error=None, status_code=400):
        """Format error response"""
        return jsonify({
            'success': False,
            'message': message,
            'error': error
        }), status_code
    
    @staticmethod
    def paginated_response(data, total, page, per_page, message="Success"):
        """Format paginated response"""
        return jsonify({
            'success': True,
            'message': message,
            'data': data,
            'pagination': {
                'total': total,
                'page': page,
                'per_page': per_page,
                'total_pages': (total + per_page - 1) // per_page
            }
        }), 200
