import logging
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from app.database.db_connection import db
from app.utils.validators import Validators
from app.utils.explainer import ResponseFormatter, AuditLogger

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
logger = logging.getLogger(__name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new user"""
    try:
        data = request.get_json()
        
        # Validate input
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validate username
        is_valid, message = Validators.validate_username(username)
        if not is_valid:
            return ResponseFormatter.error_response(message, None, 400)
        
        # Validate email
        if not Validators.validate_email(email):
            return ResponseFormatter.error_response("Invalid email format", None, 400)
        
        # Validate password
        is_valid, message = Validators.validate_password(password)
        if not is_valid:
            return ResponseFormatter.error_response(message, None, 400)
        
        # Check if user exists
        query = "SELECT user_id FROM users WHERE username = %s OR email = %s"
        existing_user = db.execute_single(query, (username, email))
        
        if existing_user:
            return ResponseFormatter.error_response(
                "Username or email already exists", 
                None, 
                409
            )
        
        # Create user
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        insert_query = """
        INSERT INTO users (username, email, password_hash, role, is_active)
        VALUES (%s, %s, %s, %s, TRUE)
        """
        
        user_id = db.execute_insert(insert_query, (username, email, password_hash, 'customer'))
        
        logger.info(f"New user registered: {username} (ID: {user_id})")
        
        return ResponseFormatter.success_response(
            {'user_id': user_id, 'username': username, 'email': email},
            "Registration successful",
            201
        )
    
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return ResponseFormatter.error_response("Registration failed", str(e), 500)


@auth_bp.route('/login', methods=['POST'])
def login():
    """User login"""
    try:
        data = request.get_json()
        
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        if not username or not password:
            return ResponseFormatter.error_response(
                "Username and password required",
                None,
                400
            )
        
        # Find user
        query = "SELECT user_id, username, email, password_hash, role, is_active FROM users WHERE username = %s"
        user = db.execute_single(query, (username,))
        
        if not user:
            logger.warning(f"Login failed: User not found - {username}")
            return ResponseFormatter.error_response(
                "Invalid username or password",
                None,
                401
            )
        
        # Check if user is active
        if not user.get('is_active'):
            return ResponseFormatter.error_response(
                "User account is inactive",
                None,
                401
            )
        
        # Verify password
        if not check_password_hash(user['password_hash'], password):
            logger.warning(f"Login failed: Invalid password for user - {username}")
            return ResponseFormatter.error_response(
                "Invalid username or password",
                None,
                401
            )
        
        # Create tokens
        access_token = create_access_token(
            identity=user['user_id'],
            additional_claims={'role': user['role'], 'username': user['username']}
        )
        refresh_token = create_refresh_token(identity=user['user_id'])
        
        # Log audit
        AuditLogger.log_action(
            claim_id=None,
            user_id=user['user_id'],
            action='User login',
            action_type='login',
            ip_address=request.remote_addr
        )
        
        logger.info(f"User login successful: {username}")
        
        return ResponseFormatter.success_response(
            {
                'access_token': access_token,
                'refresh_token': refresh_token,
                'user': {
                    'user_id': user['user_id'],
                    'username': user['username'],
                    'email': user['email'],
                    'role': user['role']
                }
            },
            "Login successful",
            200
        )
    
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return ResponseFormatter.error_response("Login failed", str(e), 500)


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    try:
        current_user_id = get_jwt_identity()
        
        # Get user role
        query = "SELECT role FROM users WHERE user_id = %s"
        user = db.execute_single(query, (current_user_id,))
        
        if not user:
            return ResponseFormatter.error_response("User not found", None, 404)
        
        # Create new access token
        access_token = create_access_token(
            identity=current_user_id,
            additional_claims={'role': user['role']}
        )
        
        return ResponseFormatter.success_response(
            {'access_token': access_token},
            "Token refreshed",
            200
        )
    
    except Exception as e:
        logger.error(f"Token refresh error: {str(e)}")
        return ResponseFormatter.error_response("Token refresh failed", str(e), 500)


@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile(current_user_id):
    """Get user profile"""
    try:
        query = """
        SELECT user_id, username, email, role, is_active, created_at, updated_at
        FROM users WHERE user_id = %s
        """
        user = db.execute_single(query, (current_user_id,))
        
        if not user:
            return ResponseFormatter.error_response("User not found", None, 404)
        
        return ResponseFormatter.success_response(user, "Profile retrieved", 200)
    
    except Exception as e:
        logger.error(f"Profile retrieval error: {str(e)}")
        return ResponseFormatter.error_response("Failed to retrieve profile", str(e), 500)


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile(current_user_id):
    """Update user profile"""
    try:
        data = request.get_json()
        
        # Only allow updating email
        email = data.get('email', '').strip()
        
        if email:
            if not Validators.validate_email(email):
                return ResponseFormatter.error_response("Invalid email format", None, 400)
            
            # Check if email already used
            query = "SELECT user_id FROM users WHERE email = %s AND user_id != %s"
            existing = db.execute_single(query, (email, current_user_id))
            
            if existing:
                return ResponseFormatter.error_response("Email already in use", None, 409)
            
            # Update email
            update_query = "UPDATE users SET email = %s WHERE user_id = %s"
            db.execute_update(update_query, (email, current_user_id))
        
        # Retrieve updated user
        query = """
        SELECT user_id, username, email, role, is_active, created_at, updated_at
        FROM users WHERE user_id = %s
        """
        user = db.execute_single(query, (current_user_id,))
        
        logger.info(f"User profile updated: ID {current_user_id}")
        
        return ResponseFormatter.success_response(user, "Profile updated", 200)
    
    except Exception as e:
        logger.error(f"Profile update error: {str(e)}")
        return ResponseFormatter.error_response("Failed to update profile", str(e), 500)


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password(current_user_id):
    """Change user password"""
    try:
        data = request.get_json()
        
        old_password = data.get('old_password', '')
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')
        
        if not old_password or not new_password or not confirm_password:
            return ResponseFormatter.error_response(
                "All password fields are required",
                None,
                400
            )
        
        if new_password != confirm_password:
            return ResponseFormatter.error_response(
                "New passwords do not match",
                None,
                400
            )
        
        # Validate new password
        is_valid, message = Validators.validate_password(new_password)
        if not is_valid:
            return ResponseFormatter.error_response(message, None, 400)
        
        # Get current password hash
        query = "SELECT password_hash FROM users WHERE user_id = %s"
        user = db.execute_single(query, (current_user_id,))
        
        if not user:
            return ResponseFormatter.error_response("User not found", None, 404)
        
        # Verify old password
        if not check_password_hash(user['password_hash'], old_password):
            return ResponseFormatter.error_response(
                "Current password is incorrect",
                None,
                401
            )
        
        # Update password
        new_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
        update_query = "UPDATE users SET password_hash = %s WHERE user_id = %s"
        db.execute_update(update_query, (new_hash, current_user_id))
        
        logger.info(f"Password changed for user: ID {current_user_id}")
        
        return ResponseFormatter.success_response(
            {},
            "Password changed successfully",
            200
        )
    
    except Exception as e:
        logger.error(f"Password change error: {str(e)}")
        return ResponseFormatter.error_response("Failed to change password", str(e), 500)
