#!/usr/bin/env python
"""
Explainable AI Insurance Claims System - Main Application Entry Point
Integrates Frontend, Backend API, and Database
"""
import os
import sys
import logging
from flask import Flask, jsonify, send_from_directory, send_file, render_template
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from app.config import config_dict

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_app(config_name='development'):
    """
    Application Factory - Creates and configures Flask app
    Integrates:
    - Database (MySQL via PyMySQL)
    - ML Models (XGBoost + Isolation Forest)
    - Backend APIs (Auth, Claims, Admin)
    - Frontend (HTML/CSS/JavaScript)
    """
    
    # Create Flask app
    app = Flask(__name__, 
                static_folder=os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static'),
                static_url_path='/static')
    
    # Load configuration from .env
    config = config_dict.get(config_name, config_dict['development'])
    app.config.from_object(config)
    
    logger.info(f"Starting Explainable AI Insurance System - {config_name} mode")
    
    # Initialize JWT for authentication
    jwt = JWTManager(app)
    logger.info("JWT authentication initialized")
    
    # Initialize CORS for cross-origin requests
    CORS(app, origins=app.config.get('CORS_ORIGINS', '*'))
    logger.info("CORS enabled")
    
    # ============================================================================
    # ERROR HANDLERS
    # ============================================================================
    @app.errorhandler(404)
    def not_found(error):
        """Handle 404 errors"""
        return jsonify({
            'success': False,
            'message': 'Resource not found',
            'error': 'NOT_FOUND'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors"""
        logger.error(f"Internal server error: {str(error)}")
        return jsonify({
            'success': False,
            'message': 'Internal server error',
            'error': 'INTERNAL_ERROR'
        }), 500
    
    # ============================================================================
    # HEALTH CHECK ENDPOINT
    # ============================================================================
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Check system health and database connection"""
        try:
            from app.database.db_connection import Database
            db = Database()
            db.execute_query("SELECT 1")
            db_status = "connected"
        except Exception as e:
            db_status = f"error: {str(e)}"
            logger.warning(f"Database health check failed: {e}")
        
        return jsonify({
            'status': 'healthy',
            'service': 'Explainable AI Insurance Claims API',
            'version': '1.0.0',
            'database': db_status,
            'environment': config_name
        }), 200
    
    # ============================================================================
    # FRONTEND ROUTES - Navigation Pages
    # ============================================================================
    frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend')
    templates_path = os.path.join(frontend_path, 'templates')
    
    def serve_html(filename):
        """Helper to serve HTML files with proper MIME type"""
        filepath = os.path.join(templates_path, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read(), 200, {'Content-Type': 'text/html; charset=utf-8'}
        except FileNotFoundError:
            logger.error(f"Template not found: {filename}")
            return f"<h1>Page not found: {filename}</h1>", 404
    
    # ============================================================================
    # USER JOURNEY ROUTES - Complete Flow: Home → Register → Login → Dashboard → Submit → Results
    # ============================================================================
    
    # STEP 1: HOME PAGE (Landing/Starting Point)
    @app.route('/', methods=['GET'])
    @app.route('/index', methods=['GET'])
    @app.route('/index.html', methods=['GET'])
    def index():
        """Home/Landing page - Entry point to system"""
        return serve_html('index.html')
    
    # STEP 2: REGISTRATION PAGE (New User Signup)
    @app.route('/register', methods=['GET'])
    @app.route('/register.html', methods=['GET'])
    def register_page():
        """Registration page - First time users"""
        return serve_html('register.html')
    
    # STEP 3: LOGIN PAGE (User Authentication)
    @app.route('/login', methods=['GET'])
    @app.route('/login.html', methods=['GET'])
    def login_page():
        """Login page - User authentication"""
        return serve_html('login.html')
    
    @app.route('/login_enhanced.html', methods=['GET'])
    def login_enhanced_page():
        """Enhanced login page with modern UI and animations"""
        return serve_html('login_enhanced.html')
    
    # STEP 4: DASHBOARD PAGE (After Login - User Hub)
    @app.route('/dashboard', methods=['GET'])
    @app.route('/dashboard.html', methods=['GET'])
    def dashboard_page():
        """Dashboard - User hub showing claims overview and statistics"""
        return serve_html('dashboard.html')
    
    @app.route('/dashboard_enhanced.html', methods=['GET'])
    def dashboard_enhanced_page():
        """Enhanced dashboard with modern stats cards and filtering"""
        return serve_html('dashboard_enhanced.html')
    
    # STEP 5: SUBMIT CLAIM PAGE (User creates new claim)
    @app.route('/submit-claim', methods=['GET'])
    @app.route('/submit_claim.html', methods=['GET'])
    def submit_claim_page():
        """Claim submission form - Users submit new insurance claims"""
        return serve_html('submit_claim.html')
    
    @app.route('/submit_claim_enhanced.html', methods=['GET'])
    def submit_claim_enhanced_page():
        """Enhanced claim form with 4-step progress and validation"""
        return serve_html('submit_claim_enhanced.html')
    
    # STEP 6: DECISION/RESULTS PAGE (AI Analysis Results)
    @app.route('/decision', methods=['GET'])
    @app.route('/decision_result.html', methods=['GET'])
    def decision_result_page():
        """Decision results - AI prediction and explanation with SHAP/LIME"""
        return serve_html('decision_result.html')
    
    # CLAIMS LIST PAGE (View all claims)
    @app.route('/claims', methods=['GET'])
    @app.route('/claims_list.html', methods=['GET'])
    def claims_list_page():
        """Claims history - All submitted claims with status"""
        return serve_html('claims_list.html')
    
    @app.route('/claims_list_enhanced.html', methods=['GET'])
    def claims_list_enhanced_page():
        """Enhanced claims list with filtering, search, and statistics"""
        return serve_html('claims_list_enhanced.html')
    
    # ADMIN PAGES
    @app.route('/admin', methods=['GET'])
    @app.route('/admin.html', methods=['GET'])
    @app.route('/admin-dashboard.html', methods=['GET'])
    def admin_dashboard_page():
        """Admin dashboard"""
        return serve_html('admin_dashboard.html')
    
    @app.route('/audit-logs', methods=['GET'])
    @app.route('/audit_logs.html', methods=['GET'])
    def audit_logs_page():
        """Audit logs viewer"""
        return serve_html('audit_logs.html')
    
    # GENERIC TEMPLATE ROUTE
    @app.route('/templates/<path:filename>', methods=['GET'])
    def serve_templates(filename):
        """Serve any template file"""
        return send_from_directory(templates_path, filename)
    
    # ============================================================================
    # STATIC FILES ROUTES - CSS, JavaScript, Images
    # ============================================================================
    static_path = os.path.join(frontend_path, 'static')
    
    @app.route('/static/css/<path:filename>', methods=['GET'])
    def serve_css(filename):
        """Serve CSS files"""
        css_path = os.path.join(static_path, 'css')
        return send_from_directory(css_path, filename)
    
    @app.route('/static/js/<path:filename>', methods=['GET'])
    def serve_js(filename):
        """Serve JavaScript files"""
        js_path = os.path.join(static_path, 'js')
        return send_from_directory(js_path, filename)
    
    @app.route('/static/img/<path:filename>', methods=['GET'])
    def serve_img(filename):
        """Serve image files"""
        img_path = os.path.join(static_path, 'img')
        return send_from_directory(img_path, filename)
    
    # ============================================================================
    # API BLUEPRINTS - Backend Routes
    # ============================================================================
    
    # Authentication API
    try:
        from app.routes.auth import auth_bp
        app.register_blueprint(auth_bp)
        logger.info("✓ Authentication API loaded")
    except Exception as e:
        logger.error(f"Failed to load Auth API: {e}")
    
    # Claims Management API
    try:
        from app.routes.claims import claims_bp
        app.register_blueprint(claims_bp)
        logger.info("✓ Claims API loaded")
    except Exception as e:
        logger.error(f"Failed to load Claims API: {e}")
    
    # Admin API
    try:
        from app.routes.admin import admin_bp
        app.register_blueprint(admin_bp)
        logger.info("✓ Admin API loaded")
    except Exception as e:
        logger.error(f"Failed to load Admin API: {e}")
    
    # ============================================================================
    # SYSTEM INFORMATION ENDPOINT
    # ============================================================================
    @app.route('/api/system-info', methods=['GET'])
    def system_info():
        """Get system and model information"""
        return jsonify({
            'system': 'Explainable AI Insurance Claims',
            'version': '1.0.0',
            'environment': config_name,
            'features': {
                'authentication': 'JWT',
                'database': 'MySQL',
                'ml_models': ['XGBoost (Approval)', 'Isolation Forest (Fraud)'],
                'explainability': ['SHAP', 'LIME']
            },
            'endpoints': {
                'health': '/api/health',
                'auth': '/api/auth/*',
                'claims': '/api/claims/*',
                'admin': '/api/admin/*'
            },
            'user_journey': {
                'step_1_home': '/',
                'step_2_register': '/register',
                'step_3_login': '/login or /login_enhanced.html',
                'step_4_dashboard': '/dashboard or /dashboard_enhanced.html',
                'step_5_submit_claim': '/submit-claim or /submit_claim_enhanced.html',
                'step_6_results': '/decision or /decision_result.html',
                'bonus_claims_list': '/claims or /claims_list_enhanced.html'
            },
            'pages': {
                'home': '/',
                'register': '/register',
                'login': '/login',
                'login_enhanced': '/login_enhanced.html',
                'dashboard': '/dashboard',
                'dashboard_enhanced': '/dashboard_enhanced.html',
                'submit_claim': '/submit-claim',
                'submit_claim_enhanced': '/submit_claim_enhanced.html',
                'decision': '/decision',
                'claims_list': '/claims',
                'claims_list_enhanced': '/claims_list_enhanced.html',
                'admin': '/admin',
                'audit_logs': '/audit-logs'
            }
        }), 200
    
    logger.info(f"Application created with config: {config_name}")
    logger.info("=" * 70)
    logger.info("✓ SYSTEM FULLY INTEGRATED")
    logger.info("=" * 70)
    
    return app

if __name__ == '__main__':
    # Get configuration from environment or use development
    env = os.getenv('FLASK_ENV', 'development')
    
    # Create application
    app = create_app(env)
    
    # Print startup information
    print("\n" + "=" * 70)
    print("EXPLAINABLE AI INSURANCE CLAIMS SYSTEM")
    print("=" * 70)
    print(f"Mode: {env}")
    print(f"Server: http://127.0.0.1:5000")
    print(f"API: http://127.0.0.1:5000/api/health")
    print("=" * 70)
    print("USER JOURNEY FLOW:")
    print("=" * 70)
    print("┌─ STEP 1: HOME PAGE (Landing Page)")
    print("│  → http://127.0.0.1:5000/")
    print("│")
    print("├─ STEP 2: REGISTRATION (New User Sign Up)")
    print("│  → http://127.0.0.1:5000/register")
    print("│")
    print("├─ STEP 3: LOGIN (User Authentication)")
    print("│  → http://127.0.0.1:5000/login")
    print("│  → http://127.0.0.1:5000/login_enhanced.html (Modern UI)")
    print("│")
    print("├─ STEP 4: DASHBOARD (User Hub & Overview)")
    print("│  → http://127.0.0.1:5000/dashboard")
    print("│  → http://127.0.0.1:5000/dashboard_enhanced.html (Modern UI)")
    print("│")
    print("├─ STEP 5: SUBMIT CLAIM (Create New Claim)")
    print("│  → http://127.0.0.1:5000/submit-claim")
    print("│  → http://127.0.0.1:5000/submit_claim_enhanced.html (Modern UI)")
    print("│")
    print("└─ STEP 6: RESULTS (AI Decision & Explanation)")
    print("   → http://127.0.0.1:5000/decision")
    print("   → http://127.0.0.1:5000/decision_result.html")
    print("=" * 70)
    print("ADDITIONAL FEATURES:")
    print("=" * 70)
    print("• Claims List: http://127.0.0.1:5000/claims")
    print("• Claims Enhanced: http://127.0.0.1:5000/claims_list_enhanced.html")
    print("• Admin Dashboard: http://127.0.0.1:5000/admin")
    print("• Audit Logs: http://127.0.0.1:5000/audit-logs")
    print("=" * 70)
    print("TEST CREDENTIALS:")
    print("=" * 70)
    print("  • Username: john_doe")
    print("  • Password: TestPassword123!")
    print("=" * 70 + "\n")
    
    # Run Flask application
    # For production, use: gunicorn -w 4 -b 0.0.0.0:5000 run:app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=(env == 'development'),
        use_reloader=(env == 'development')
    )
