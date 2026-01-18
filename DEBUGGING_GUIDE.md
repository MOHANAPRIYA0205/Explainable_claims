# Quick Debugging Guide

## Browser Console Debugging (F12)

### Clear Cache & Storage
```javascript
// Clear all browser storage
localStorage.clear();
sessionStorage.clear();
// Then refresh the page
location.reload();
```

### Check API Base URL
```javascript
// In browser console, check what URL is being used:
apiClient.baseURL
// Should show: http://127.0.0.1:5000/api
```

### Manually Test API Endpoint
```javascript
// Test if API is reachable
fetch('http://127.0.0.1:5000/api/health')
    .then(r => r.json())
    .then(data => console.log('API Status:', data));
```

### Get Current User
```javascript
// Check if user is logged in
const user = AuthService.getCurrentUser();
console.log('Current user:', user);
console.log('User ID:', user?.user_id);
```

### Test Claim Submission Manually
```javascript
// Get auth token
const token = localStorage.getItem('insurance_access_token');
console.log('Token:', token);

// Submit claim manually
fetch('http://127.0.0.1:5000/api/claims', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({
        policy_number: 'POL-2024-001',
        claim_amount: 5000,
        claim_date: '2024-01-15',
        claim_reason: 'Vehicle Accident',
        claim_description: 'Test claim',
        policy_type: 'Auto',
        policyholder_age: 45,
        claim_frequency: 0,
        years_as_customer: 8
    })
})
.then(r => r.json())
.then(data => console.log('Response:', data))
.catch(err => console.error('Error:', err));
```

## Flask Server Debugging

### Enable Verbose Logging
In `backend/run.py`, change:
```python
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='127.0.0.1', port=5000)  # debug=True
```

### Check Database Connection
```python
# In terminal, in the backend directory:
python
from app.database.db_connection import db
connection = db.connect()
print("Database connected:", connection)
```

### Test Route Directly
```python
# In terminal:
python
from app import create_app
app = create_app()
with app.test_client() as client:
    # This should work without authentication issues
    response = client.get('/api/health')
    print(response.json)
```

## Network Tab Debugging (F12 → Network)

1. Open Network tab
2. Clear existing requests
3. Submit claim
4. Look for request to `/api/claims`
5. Check:
   - **Status**: Should be 201 (Created)
   - **Headers**: 
     - Authorization header present?
     - Content-Type: application/json?
   - **Response**: Should show success message with claim_id

## Common Error Messages & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| 401 Unauthorized | No/Invalid JWT token | Login again, clear cache |
| 404 Not Found | Wrong API endpoint | Check endpoint URL in console |
| 500 Internal Error | Server error | Check Flask console for traceback |
| CORS error | Cross-origin blocked | Already fixed, try hard refresh (Ctrl+Shift+R) |
| "failed to fetch" | Network error | Check if Flask is running on correct port |

## MySQL Debugging

### Check Database Connection
```bash
mysql -h localhost -u root -p -D insurance_claims
```

### Verify Tables
```sql
SHOW TABLES;
SELECT COUNT(*) FROM claims;
SELECT COUNT(*) FROM users;
```

### Check Recent Claim
```sql
SELECT * FROM claims ORDER BY created_at DESC LIMIT 1;
```

### View Audit Logs
```sql
SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 10;
```

---
**Quick Start**: F12 → Console → Check messages when submitting claim
