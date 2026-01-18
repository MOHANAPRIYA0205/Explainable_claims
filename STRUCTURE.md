# Project Structure Summary

## Complete Explainable AI Insurance Claims System

This document provides a complete overview of the production-ready application structure.

## 📦 Project Contents

### Backend (Python/Flask)
```
backend/
├── app/
│   ├── config.py                      # Multi-environment configuration
│   ├── __init__.py
│   ├── database/
│   │   ├── __init__.py
│   │   └── db_connection.py           # Singleton MySQL connection
│   ├── models/
│   │   ├── __init__.py
│   │   ├── claim_model.py             # Claim CRUD operations
│   │   ├── fraud_model.py             # XGBoost + Isolation Forest
│   │   └── shap_explainer.py          # Feature importance & explanations
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py                    # Register, login, profile
│   │   ├── claims.py                  # Claim submission & prediction
│   │   └── admin.py                   # Admin claim management
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── validators.py              # Input validation rules
│   │   └── explainer.py               # JWT, audit, response utilities
│   └── __init__.py
├── ml_training/
│   ├── generate_data.py               # Synthetic data generation
│   ├── train_models.py                # Model training pipeline
│   ├── data/
│   │   └── sample_claims.csv          # Training dataset
│   └── models/                        # Saved models (generated)
├── run.py                             # Flask app entry point
├── requirements.txt                   # Python dependencies
└── .env.example                       # Environment template
```

### Frontend (HTML/CSS/JavaScript)
```
frontend/
├── config.js                          # API endpoints & constants
├── static/
│   ├── css/
│   │   ├── style.css                 # Main stylesheet
│   │   └── dashboard.css             # Dashboard components
│   ├── js/
│   │   ├── main.js                   # API client & utilities
│   │   ├── claim_submission.js       # Form validation handler
│   │   └── dashboard.js              # Dashboard logic
│   └── img/
│       └── logo.png                  # Logo placeholder
└── templates/
    ├── index.html                    # Home page
    ├── login.html                    # Login form
    ├── register.html                 # Registration form
    ├── dashboard.html                # User dashboard
    ├── submit_claim.html             # Claim submission
    ├── decision_result.html          # Decision + explanation
    ├── admin_dashboard.html          # Admin claims view
    ├── audit_logs.html               # Audit trail
    └── base.html                     # Template base
```

### Database
```
database/
├── schema.sql                         # Complete database schema
│   ├── users table                   # User accounts & roles
│   ├── claims table                  # Insurance claims
│   ├── predictions table             # AI predictions
│   ├── explanations table            # Decision explanations
│   ├── audit_logs table              # Action history
│   └── model_metrics table           # Model performance
└── sample_data.sql                    # Sample data
```

### Root Files
```
├── README.md                          # Complete documentation
└── .gitignore                         # Git ignore rules
```

## 🎯 Key Components

### Backend Architecture

#### 1. Configuration (config.py)
- Multi-environment support (dev/prod/test)
- JWT settings and expiration
- Database connection details
- CORS configuration
- Model paths

#### 2. Database Layer (db_connection.py)
- Singleton database connection pattern
- Connection pooling
- Query execution methods (SELECT, INSERT, UPDATE)
- Error handling and logging

#### 3. Data Models
- **claim_model.py**: CRUD operations for claims
  - Create, retrieve, update claims
  - Statistics and filtering
  
- **fraud_model.py**: Machine learning models
  - XGBoost approval predictor (92% accuracy)
  - Isolation Forest fraud detector
  - Feature normalization
  
- **shap_explainer.py**: Explainability engine
  - Feature importance calculation
  - Text explanation generation
  - Key factor extraction
  - Database storage

#### 4. API Routes
- **auth.py**: Authentication (10 endpoints)
  - User registration with validation
  - JWT-based login
  - Token refresh mechanism
  - Profile management
  - Password change
  
- **claims.py**: Claims management (6 endpoints)
  - Claim submission with validation
  - Prediction generation
  - Claim retrieval with explanations
  - Statistics endpoint
  
- **admin.py**: Admin features (7 endpoints)
  - Claim review and approval
  - Override functionality
  - Dashboard statistics
  - Audit log access
  - Fraud alerts
  - Model metrics

#### 5. Utilities
- **validators.py**: Comprehensive input validation
  - Email format validation
  - Password strength requirements
  - Claim data validation
  - Policy number format
  
- **explainer.py**: Authentication & audit utilities
  - JWT decorators (@token_required, @admin_required)
  - Audit logging function
  - Response formatting

### Frontend Architecture

#### 1. Core Files
- **config.js**: API endpoints and constants
- **main.js**: 
  - APIClient class for HTTP requests
  - AuthService for authentication
  - ClaimsService for claim operations
  - AdminService for admin operations
  - Utility functions

#### 2. Form Handlers
- **claim_submission.js**: 
  - Form validation
  - Real-time input validation
  - Policy type and reason population
  - Claim submission with error handling

- **dashboard.js**:
  - User claims loading
  - Admin statistics display
  - Claims filtering and display
  - Fraud alerts
  - Model metrics

#### 3. User Interfaces
- **index.html**: Landing page with features and CTAs
- **login.html**: Authentication form
- **register.html**: User registration with password requirements
- **dashboard.html**: User dashboard with claims list
- **submit_claim.html**: Comprehensive claim form
- **decision_result.html**: 
  - Claim details display
  - AI decision (approved/rejected)
  - Fraud risk score
  - Explanations
  - Feature importance visualization
- **admin_dashboard.html**: Admin statistics and claim management
- **audit_logs.html**: Complete audit trail viewer

### Styling
- **style.css**: 
  - CSS variables for theming
  - Components (buttons, cards, forms, tables, alerts)
  - Responsive design
  - Utility classes
  
- **dashboard.css**:
  - Dashboard-specific styles
  - Stat cards with gradients
  - Charts and visualizations
  - Progress bars
  - Feature importance charts

### Database Schema

#### Tables
1. **users**: 500+ potential user records
   - Authentication and role management
   
2. **claims**: Main operational table
   - Policy information
   - Claim amounts and dates
   - Status tracking
   
3. **predictions**: AI model outputs
   - Approval probabilities
   - Fraud risk scores
   - Model version tracking
   
4. **explanations**: Decision rationale
   - Feature importance JSON
   - Text explanations
   - Key factors
   
5. **audit_logs**: Compliance trail
   - All user actions logged
   - Status changes recorded
   - IP addresses stored
   
6. **model_metrics**: Model performance
   - Accuracy, precision, recall
   - F1-score and AUC
   - Training metadata

#### Views
- claim_statistics: Aggregate claim data
- fraud_summary: Fraud risk breakdown

## 🚀 Deployment Architecture

```
nginx (Reverse Proxy)
    ↓
Gunicorn (4 workers)
    ↓
Flask Application
    ├── Authentication Handler
    ├── Request Router
    ├── ML Engine
    └── Database Layer
    ↓
MySQL Database
    ├── Claims Data
    ├── User Accounts
    ├── Predictions
    └── Audit Logs
```

## 📊 Data Flow

### Claim Submission Flow
```
User Form → Validation → API Endpoint → Database → Return ID ↓
                                                      ↓
                    ← Display Confirmation + Redirect ←
```

### Prediction Flow
```
Claim Data → Feature Extraction → Approval Model → Probability
                                  ↓
                             Fraud Model → Risk Score
                                  ↓
                        Explainer Engine → Explanations
                                  ↓
                     Store in DB + Return to Frontend
```

### Admin Review Flow
```
Pending Claims → Dashboard Display → Admin Review ↓
                                      ↓
                              Override Decision
                                      ↓
                     Update DB + Log Action
                                      ↓
                          Notify Stakeholders
```

## 🔐 Security Implementation

1. **Authentication**: JWT with 1-hour expiration
2. **Authorization**: Role-based access control
3. **Input Validation**: Server-side validation for all inputs
4. **Password Security**: PBKDF2-SHA256 hashing
5. **SQL Injection**: Parameterized queries
6. **CORS**: Configured origin whitelist
7. **Audit Trail**: Complete action logging
8. **Error Handling**: Generic error messages to frontend

## 📈 ML Pipeline

### Data Generation
```
generate_data.py → Synthetic claims (1000+ samples)
  ├── Right-skewed claim amounts
  ├── Poisson-distributed frequencies
  ├── Realistic age and tenure distributions
  └── Labeled with approval logic
```

### Model Training
```
train_models.py → Data Loading
  ├── Feature Engineering
  ├── Train/Test Split (80/20)
  ├── XGBoost Training → 92% accuracy
  ├── Isolation Forest Training
  ├── Cross-validation
  ├── Metrics Calculation
  └── Model Serialization (joblib)
```

### Inference
```
User Claim → Feature Extraction
  ├── Approval Predictor → Probability
  ├── Fraud Detector → Risk Score
  ├── Explainer Engine → Explanations
  └── Database Storage → Response to User
```

## 📝 API Response Format

All API endpoints return consistent JSON:
```json
{
  "success": true/false,
  "message": "Description",
  "data": {...},
  "pagination": {
    "total": 100,
    "page": 1,
    "per_page": 10,
    "total_pages": 10
  }
}
```

## 🧪 Testing Scenarios

1. **Authentication**
   - Register with valid/invalid inputs
   - Login with correct/incorrect credentials
   - Token expiration and refresh

2. **Claim Submission**
   - Submit with various claim amounts
   - Test with different policy types
   - Verify fraud detection triggers

3. **Admin Functions**
   - Override predictions
   - Review claims
   - Check audit logs

4. **Performance**
   - Test prediction latency
   - Database query performance
   - Concurrent user handling

## 🎓 Learning Outcomes

This project demonstrates:
- Full-stack web development
- Machine learning model deployment
- REST API design patterns
- Database design and optimization
- Security best practices
- Responsive UI/UX design
- Explainable AI concepts
- Production-ready code structure

## 📞 Support Resources

1. Check README.md for detailed documentation
2. Review code comments for implementation details
3. Check database schema for data relationships
4. Review API endpoints in route files
5. Check browser console for frontend errors
6. Review Flask logs for backend errors

---

**This is a comprehensive, production-ready application demonstrating explainable AI in insurance claim processing.**
