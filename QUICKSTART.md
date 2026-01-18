# 🚀 Quick Setup Guide

## 5-Minute Setup

### Step 1: Prepare Environment
```bash
# Navigate to project
cd explainable-ai-insurance

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### Step 2: Database Setup
```bash
# Create database
mysql -u root -p << EOF
CREATE DATABASE IF NOT EXISTS insurance_claims;
USE insurance_claims;
EOF

# Import schema and sample data
mysql -u root -p insurance_claims < database/schema.sql
mysql -u root -p insurance_claims < database/sample_data.sql

# Verify
mysql -u root -p -e "USE insurance_claims; SELECT COUNT(*) FROM users;"
```

### Step 3: Configuration
```bash
# Create .env file in backend/
cd backend
cat > .env << EOF
FLASK_ENV=development
JWT_SECRET_KEY=your-secret-key-here
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=insurance_claims
CORS_ORIGINS=http://localhost:5000,http://localhost:3000
EOF
```

### Step 4: Train Models (Optional)
```bash
# Generate synthetic data and train models
cd ml_training
python generate_data.py
python train_models.py
cd ..
```

### Step 5: Run Application
```bash
# Start Flask server
python run.py

# Backend available at: http://localhost:5000
# Frontend available at: http://localhost:5000/templates/index.html
```

## 🔑 Test Credentials

| Role | Username | Password |
|------|----------|----------|
| Customer | john_doe | TestPassword123! |
| Underwriter | underwriter_1 | TestPassword123! |
| Admin | admin_user | TestPassword123! |

**Important**: Change these passwords in production!

## 📌 Key Endpoints

### Authentication
- `POST /api/auth/register` - Create account
- `POST /api/auth/login` - Login with credentials

### Claims
- `POST /api/claims` - Submit new claim
- `GET /api/claims/{id}` - View claim details
- `POST /api/claims/predict/{id}` - Get AI decision

### Admin
- `GET /api/admin/claims` - View all claims
- `GET /api/admin/dashboard/statistics` - Dashboard data

## 🐛 Troubleshooting

### MySQL Error: "Access denied"
```bash
# Check MySQL is running
mysql -u root -p -e "SELECT 1;"

# Update .env with correct credentials
```

### Port 5000 Already in Use
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Mac/Linux
lsof -i :5000
kill -9 <PID>
```

### Module Not Found Error
```bash
# Reinstall dependencies
pip install -r backend/requirements.txt --force-reinstall
```

### Database Connection Error
```bash
# Verify database exists
mysql -u root -p -e "SHOW DATABASES;" | grep insurance_claims

# If missing, run schema
mysql -u root -p insurance_claims < database/schema.sql
```

## 📊 Application Flow

1. **Home Page** → index.html
   - Overview of features
   - Links to login/register

2. **Registration** → register.html
   - Create new account
   - Password validation

3. **Login** → login.html
   - Authenticate with username/password
   - Receive JWT token

4. **Dashboard** → dashboard.html
   - View your claims
   - Admin sees statistics

5. **Submit Claim** → submit_claim.html
   - Fill claim form
   - Client-side validation

6. **Decision** → decision_result.html
   - View AI decision
   - Read explanation
   - See fraud risk

7. **Admin Panel** → admin_dashboard.html (admin only)
   - Manage all claims
   - Review decisions
   - Monitor fraud alerts

## 💡 Example Claim Scenarios

### Scenario 1: Likely Approved
- Amount: $2,500
- Reason: Medical expense
- Customer tenure: 5+ years
- No previous claims
- **Expected**: ✅ APPROVED

### Scenario 2: Likely Rejected
- Amount: $45,000
- Reason: Car accident
- Customer tenure: 2 months
- 4+ claims in 2 years
- **Expected**: ❌ REJECTED

### Scenario 3: Flagged for Review
- Amount: $12,000
- Reason: Property damage
- Customer tenure: 3 years
- 3 claims in 5 years
- **Expected**: 🔍 UNDER REVIEW

## 🎯 Next Steps

1. ✅ Complete the 5-minute setup above
2. 🧪 Test with sample credentials
3. 📝 Submit a test claim
4. 🤖 View AI prediction and explanation
5. 🔐 Login as admin to review claims
6. 📚 Review code and documentation
7. 🚀 Customize for your needs

## 📞 Support

- **Documentation**: See README.md
- **Code Comments**: Check source files
- **Database**: See database/schema.sql
- **API**: Check route files in backend/app/routes/
- **Frontend**: Check templates and static files

## 🔧 Configuration Options

Edit `backend/.env`:
```env
# Debug mode
FLASK_ENV=development|production

# Database
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=insurance_claims

# Security
JWT_SECRET_KEY=your-long-random-key

# CORS
CORS_ORIGINS=http://localhost:5000,http://localhost:3000

# Models
MODEL_PATH=./ml_training/models
```

## 📈 Monitoring

### Check Logs
```bash
# Backend logs appear in console
# View application health
curl http://localhost:5000/api/health
```

### Database Monitoring
```bash
# Connect to database
mysql -u root -p insurance_claims

# View claims
SELECT COUNT(*) FROM claims;

# View predictions
SELECT COUNT(*) FROM predictions;

# View audit logs
SELECT * FROM audit_logs LIMIT 10;
```

## 🎓 Learning Path

1. **Understand the Flow**: Read README.md
2. **Explore Frontend**: Check templates/
3. **Explore Backend**: Check app/ directory
4. **Review Database**: Check database/schema.sql
5. **Study ML Models**: Check ml_training/
6. **Test API**: Use Postman or curl

---

**Ready to launch? Run:** `python run.py`
