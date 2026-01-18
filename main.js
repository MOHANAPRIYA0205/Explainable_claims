// Main JavaScript - API and Utilities

class APIClient {
    constructor() {
        // Use current window location to determine API base URL
        const protocol = window.location.protocol;
        const host = window.location.hostname;
        const port = window.location.port;
        const baseHost = port ? `${host}:${port}` : host;
        this.baseURL = `${protocol}//${baseHost}/api`;
        this.timeout = 30000;
        console.log('APIClient initialized with baseURL:', this.baseURL);
    }

    getHeaders() {
        const token = localStorage.getItem('insurance_access_token');
        return {
            'Content-Type': 'application/json',
            'Authorization': token ? `Bearer ${token}` : ''
        };
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: this.getHeaders(),
            timeout: this.timeout,
            ...options
        };

        try {
            console.log(`API Request: ${config.method || 'GET'} ${url}`);
            
            const response = await fetch(url, config);
            
            if (response.status === 401) {
                console.log('Received 401, attempting token refresh');
                // Token expired, try refresh
                const refreshed = await this.refreshToken();
                if (refreshed) {
                    config.headers = this.getHeaders();
                    const retryResponse = await fetch(url, config);
                    return retryResponse.json();
                } else {
                    this.redirectToLogin();
                }
            }

            let data;
            try {
                data = await response.json();
            } catch (parseError) {
                console.error('Failed to parse JSON response:', parseError);
                console.error('Response text:', response.text);
                throw new Error(`Invalid JSON response from server: ${response.statusText}`);
            }
            
            console.log(`API Response Status: ${response.status}`, data);
            
            if (!response.ok) {
                throw new Error(data.message || data.error || `API request failed with status ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            console.error('Error type:', error.name);
            console.error('Error message:', error.message);
            throw error;
        }
    }

    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }

    async post(endpoint, body) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(body)
        });
    }

    async put(endpoint, body) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(body)
        });
    }

    async refreshToken() {
        try {
            const refreshToken = localStorage.getItem('insurance_refresh_token');
            if (!refreshToken) return false;

            const response = await fetch(`${this.baseURL}/auth/refresh`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${refreshToken}`
                }
            });

            const data = await response.json();
            if (data.success && data.data.access_token) {
                localStorage.setItem('insurance_access_token', data.data.access_token);
                return true;
            }
            return false;
        } catch (error) {
            console.error('Token refresh failed:', error);
            return false;
        }
    }

    redirectToLogin() {
        localStorage.clear();
        window.location.href = '/login.html';
    }
}

// Global API client instance
const apiClient = new APIClient();

// Auth Service
class AuthService {
    static async register(username, email, password) {
        return apiClient.post('/auth/register', {
            username,
            email,
            password
        });
    }

    static async login(username, password) {
        const response = await apiClient.post('/auth/login', {
            username,
            password
        });

        if (response.success) {
            const { access_token, refresh_token, user } = response.data;
            localStorage.setItem('insurance_access_token', access_token);
            localStorage.setItem('insurance_refresh_token', refresh_token);
            localStorage.setItem('insurance_user_data', JSON.stringify(user));
        }

        return response;
    }

    static async getProfile() {
        return apiClient.get('/auth/profile');
    }

    static async logout() {
        localStorage.clear();
        window.location.href = '/login.html';
    }

    static getCurrentUser() {
        const user = localStorage.getItem('insurance_user_data');
        return user ? JSON.parse(user) : null;
    }

    static isLoggedIn() {
        return !!localStorage.getItem('insurance_access_token');
    }
}

// Claims Service
class ClaimsService {
    static async submitClaim(claimData) {
        return apiClient.post('/claims', claimData);
    }

    static async getClaim(claimId) {
        return apiClient.get(`/claims/${claimId}`);
    }

    static async getUserClaims(page = 1, perPage = 10) {
        const user = AuthService.getCurrentUser();
        if (!user || !user.user_id) {
            throw new Error('User not authenticated or user_id not found');
        }
        return apiClient.get(`/claims/user/${user.user_id}?page=${page}&per_page=${perPage}`);
    }

    static async predictClaim(claimId) {
        return apiClient.post(`/claims/predict/${claimId}`, {});
    }

    static async getStatistics() {
        return apiClient.get('/claims/statistics');
    }
}

// Admin Service
class AdminService {
    static async getAllClaims(status = null, page = 1, perPage = 20) {
        let endpoint = `/admin/claims?page=${page}&per_page=${perPage}`;
        if (status) endpoint += `&status=${status}`;
        return apiClient.get(endpoint);
    }

    static async reviewClaim(claimId, action, reason = '') {
        return apiClient.post(`/admin/claims/${claimId}/review`, {
            action,
            reason
        });
    }

    static async overrideClaim(claimId, status, reason = '') {
        return apiClient.post(`/admin/claims/${claimId}/override`, {
            status,
            reason
        });
    }

    static async getDashboardStatistics() {
        return apiClient.get('/admin/dashboard/statistics');
    }

    static async getAuditLogs(claimId = null, page = 1) {
        let endpoint = `/admin/audit-logs?page=${page}`;
        if (claimId) endpoint += `&claim_id=${claimId}`;
        return apiClient.get(endpoint);
    }

    static async getFraudAlerts() {
        return apiClient.get('/admin/fraud-alerts');
    }

    static async getModelMetrics() {
        return apiClient.get('/admin/model-metrics');
    }
}

// Utility Functions
function showMessage(message, type = 'info') {
    const alertClass = `alert-${type}`;
    const alert = document.createElement('div');
    alert.className = `alert ${alertClass}`;
    alert.textContent = message;
    
    document.body.insertBefore(alert, document.body.firstChild);
    
    setTimeout(() => {
        alert.remove();
    }, 5000);
}

function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(value);
}

function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatDateTime(dateString) {
    return new Date(dateString).toLocaleString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function getStatusBadge(status) {
    const badges = {
        'approved': '<span class="badge badge-approved">Approved</span>',
        'rejected': '<span class="badge badge-rejected">Rejected</span>',
        'pending': '<span class="badge badge-pending">Pending</span>',
        'under_review': '<span class="badge badge-review">Under Review</span>'
    };
    return badges[status] || status;
}

function getRiskBadge(riskLevel) {
    const badges = {
        'low': '<span class="badge badge-low">Low Risk</span>',
        'medium': '<span class="badge badge-medium">Medium Risk</span>',
        'high': '<span class="badge badge-high">High Risk</span>'
    };
    return badges[riskLevel] || riskLevel;
}

function calculatePercentage(value) {
    return (value * 100).toFixed(1) + '%';
}

// Export for Node.js/Module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        APIClient,
        AuthService,
        ClaimsService,
        AdminService
    };
}
