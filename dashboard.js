// Dashboard Handler

document.addEventListener('DOMContentLoaded', async function() {
    // Check authentication
    if (!AuthService.isLoggedIn()) {
        window.location.href = '/login.html';
        return;
    }
    
    const user = AuthService.getCurrentUser();
    document.getElementById('username').textContent = user.username || 'User';
    
    // Load user claims
    await loadUserClaims();
    
    // If admin, load admin dashboard
    if (user.role === 'admin' || user.role === 'underwriter') {
        await loadAdminDashboard();
    }
});

async function loadUserClaims() {
    try {
        const response = await ClaimsService.getUserClaims(1, 10);
        
        if (response.success && response.data) {
            displayClaims(response.data);
        }
    } catch (error) {
        console.error('Error loading claims:', error);
        showMessage('Failed to load claims', 'danger');
    }
}

function displayClaims(claims) {
    const claimsContainer = document.getElementById('claimsContainer');
    if (!claimsContainer) return;
    
    if (!claims || claims.length === 0) {
        claimsContainer.innerHTML = '<p>No claims found. Submit your first claim now!</p>';
        return;
    }
    
    let html = '<table class="claims-table"><thead><tr>';
    html += '<th>Claim ID</th><th>Amount</th><th>Reason</th><th>Date</th><th>Status</th><th>Action</th>';
    html += '</tr></thead><tbody>';
    
    claims.forEach(claim => {
        html += `<tr>
            <td class="claim-id">#${claim.claim_id}</td>
            <td class="claim-amount">${formatCurrency(claim.claim_amount)}</td>
            <td>${claim.claim_reason}</td>
            <td>${formatDate(claim.claim_date)}</td>
            <td>${getStatusBadge(claim.claim_status)}</td>
            <td><a href="/decision_result.html?claim_id=${claim.claim_id}" class="btn btn-sm btn-primary">View</a></td>
        </tr>`;
    });
    
    html += '</tbody></table>';
    claimsContainer.innerHTML = html;
}

async function loadAdminDashboard() {
    try {
        const response = await AdminService.getDashboardStatistics();
        
        if (response.success && response.data) {
            displayAdminStats(response.data);
            await loadFraudAlerts();
            await loadAllClaims();
        }
    } catch (error) {
        console.error('Error loading admin dashboard:', error);
    }
}

function displayAdminStats(data) {
    const statsContainer = document.getElementById('adminStatsContainer');
    if (!statsContainer) return;
    
    const stats = data.claim_statistics || {};
    const fraud = data.fraud_statistics || {};
    const metrics = data.model_metrics || {};
    
    let html = '<div class="stats-grid">';
    
    // Total claims
    html += `<div class="stat-card">
        <div class="stat-label">Total Claims</div>
        <div class="stat-value">${stats.total_claims || 0}</div>
        <div class="stat-change">$${formatCurrency(stats.total_amount || 0)}</div>
    </div>`;
    
    // Approved
    html += `<div class="stat-card green">
        <div class="stat-label">Approved</div>
        <div class="stat-value">${stats.approved_count || 0}</div>
        <div class="stat-change">${stats.total_claims ? ((stats.approved_count || 0) / stats.total_claims * 100).toFixed(1) : 0}%</div>
    </div>`;
    
    // Rejected
    html += `<div class="stat-card red">
        <div class="stat-label">Rejected</div>
        <div class="stat-value">${stats.rejected_count || 0}</div>
        <div class="stat-change">${stats.total_claims ? ((stats.rejected_count || 0) / stats.total_claims * 100).toFixed(1) : 0}%</div>
    </div>`;
    
    // High Risk
    html += `<div class="stat-card yellow">
        <div class="stat-label">High Risk</div>
        <div class="stat-value">${fraud.high_risk_count || 0}</div>
        <div class="stat-change">Fraud alerts</div>
    </div>`;
    
    // Model Accuracy
    if (metrics.accuracy) {
        html += `<div class="stat-card blue">
            <div class="stat-label">Model Accuracy</div>
            <div class="stat-value">${(metrics.accuracy * 100).toFixed(1)}%</div>
            <div class="stat-change">AUC: ${(metrics.auc_score * 100).toFixed(1)}%</div>
        </div>`;
    }
    
    html += '</div>';
    statsContainer.innerHTML = html;
}

async function loadFraudAlerts() {
    try {
        const response = await AdminService.getFraudAlerts();
        
        if (response.success && response.data) {
            displayFraudAlerts(response.data);
        }
    } catch (error) {
        console.error('Error loading fraud alerts:', error);
    }
}

function displayFraudAlerts(alerts) {
    const alertsContainer = document.getElementById('fraudAlertsContainer');
    if (!alertsContainer || !alerts || alerts.length === 0) return;
    
    let html = '<div class="alert alert-danger"><strong>⚠️ Fraud Alerts:</strong><ul style="margin-top: 0.5rem;">';
    
    alerts.slice(0, 5).forEach(alert => {
        html += `<li>Claim #${alert.claim_id}: $${formatCurrency(alert.claim_amount)} (Risk: ${(alert.fraud_risk_score * 100).toFixed(1)}%)</li>`;
    });
    
    if (alerts.length > 5) {
        html += `<li><strong>... and ${alerts.length - 5} more</strong></li>`;
    }
    
    html += '</ul></div>';
    alertsContainer.innerHTML = html;
}

async function loadAllClaims() {
    try {
        const response = await AdminService.getAllClaims(null, 1, 20);
        
        if (response.success && response.data) {
            displayAllClaims(response.data);
        }
    } catch (error) {
        console.error('Error loading all claims:', error);
    }
}

function displayAllClaims(claims) {
    const claimsContainer = document.getElementById('allClaimsContainer');
    if (!claimsContainer || !claims) return;
    
    let html = '<table class="claims-table"><thead><tr>';
    html += '<th>ID</th><th>Amount</th><th>Reason</th><th>Status</th><th>Fraud Risk</th><th>Actions</th>';
    html += '</tr></thead><tbody>';
    
    claims.forEach(claim => {
        html += `<tr>
            <td>#${claim.claim_id}</td>
            <td>${formatCurrency(claim.claim_amount)}</td>
            <td>${claim.claim_reason}</td>
            <td>${getStatusBadge(claim.claim_status)}</td>
            <td>
                <span class="badge badge-low">Low</span>
            </td>
            <td>
                <a href="/admin_dashboard.html?claim_id=${claim.claim_id}" class="btn btn-sm btn-primary">Review</a>
            </td>
        </tr>`;
    });
    
    html += '</tbody></table>';
    claimsContainer.innerHTML = html;
}

// Logout handler
function logout() {
    if (confirm('Are you sure you want to logout?')) {
        AuthService.logout();
    }
}
