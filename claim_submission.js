// Claim Submission Form Handler - Correctly structured

// ============================================================
// HELPER FUNCTIONS - DEFINED FIRST
// ============================================================

function showMessage(message, type = 'info') {
    console.log(`[${type.toUpperCase()}] ${message}`);
    
    let alertDiv = document.querySelector('.alert');
    if (!alertDiv) {
        alertDiv = document.createElement('div');
        const form = document.getElementById('claimForm');
        if (form && form.parentNode) {
            form.parentNode.insertBefore(alertDiv, form);
        }
    }
    
    alertDiv.className = `alert alert-${type}`;
    alertDiv.innerHTML = message;
    alertDiv.style.display = 'block';
    alertDiv.style.padding = '1rem';
    alertDiv.style.marginBottom = '1rem';
    alertDiv.style.borderRadius = '0.25rem';
    
    if (type === 'danger') {
        alertDiv.style.backgroundColor = '#f8d7da';
        alertDiv.style.color = '#721c24';
        alertDiv.style.borderLeft = '4px solid #f5c6cb';
    } else if (type === 'success') {
        alertDiv.style.backgroundColor = '#d4edda';
        alertDiv.style.color = '#155724';
        alertDiv.style.borderLeft = '4px solid #c3e6cb';
    } else if (type === 'warning') {
        alertDiv.style.backgroundColor = '#fff3cd';
        alertDiv.style.color = '#856404';
        alertDiv.style.borderLeft = '4px solid #ffeaa7';
    } else {
        alertDiv.style.backgroundColor = '#d1ecf1';
        alertDiv.style.color = '#0c5460';
        alertDiv.style.borderLeft = '4px solid #bee5eb';
    }
    
    if (type !== 'danger') {
        setTimeout(() => {
            alertDiv.style.display = 'none';
        }, 5000);
    }
}

function populatePolicyTypes() {
    console.log('populatePolicyTypes() called');
    const policyTypeSelect = document.getElementById('policy_type');
    console.log('Policy type select element found:', !!policyTypeSelect);
    
    if (!policyTypeSelect) {
        console.error('ERROR: policy_type select element not found!');
        return;
    }
    
    while (policyTypeSelect.options.length > 1) {
        policyTypeSelect.remove(1);
    }
    
    const types = ['Auto', 'Health', 'Home', 'Dental', 'Travel'];
    types.forEach(type => {
        const option = document.createElement('option');
        option.value = type;
        option.textContent = type;
        policyTypeSelect.appendChild(option);
    });
    
    console.log(`✓ Policy types added: ${types.length} options`);
}

function populateClaimReasons() {
    console.log('populateClaimReasons() called');
    const reasonSelect = document.getElementById('claim_reason');
    console.log('Claim reason select element found:', !!reasonSelect);
    
    if (!reasonSelect) {
        console.error('ERROR: claim_reason select element not found!');
        return;
    }
    
    while (reasonSelect.options.length > 1) {
        reasonSelect.remove(1);
    }
    
    const reasons = [
        { value: 'accident', label: 'Vehicle Accident' },
        { value: 'medical_expense', label: 'Medical Expense' },
        { value: 'property_damage', label: 'Property Damage' },
        { value: 'theft', label: 'Theft' },
        { value: 'illness', label: 'Illness' },
        { value: 'fire', label: 'Fire Damage' },
        { value: 'flood', label: 'Flood Damage' }
    ];
    
    reasons.forEach(reason => {
        const option = document.createElement('option');
        option.value = reason.value;
        option.textContent = reason.label;
        reasonSelect.appendChild(option);
    });
    
    console.log(`✓ Claim reasons added: ${reasons.length} options`);
}

// ============================================================
// MAIN INITIALIZATION
// ============================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('=== Claim Form Initialization Started ===');
    
    // Populate dropdowns
    populatePolicyTypes();
    populateClaimReasons();
    console.log('✓ Dropdowns populated');
    
    // Set default claim date to today
    const claimDateInput = document.getElementById('claim_date');
    if (claimDateInput) {
        const today = new Date().toISOString().split('T')[0];
        claimDateInput.value = today;
        claimDateInput.max = today;
        console.log('✓ Claim date set to today:', today);
    }
    
    // Get form element
    const form = document.getElementById('claimForm');
    if (!form) {
        console.error('ERROR: claimForm element not found!');
        return;
    }
    
    console.log('✓ Form element found');
    
    // ========================================================
    // FORM SUBMISSION HANDLER
    // ========================================================
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        console.log('Form submitted');
        
        // Check authentication
        if (!AuthService.isLoggedIn()) {
            showMessage('Please login to submit a claim', 'danger');
            window.location.href = '/login.html';
            return;
        }
        
        // Get form data
        const formData = new FormData(form);
        
        console.log('Raw form values:');
        for (let [key, value] of formData.entries()) {
            console.log(`  ${key}: "${value}"`);
        }
        
        const claimData = {
            policy_number: (formData.get('policy_number') || '').trim(),
            claim_amount: parseFloat(formData.get('claim_amount')),
            claim_reason: (formData.get('claim_reason') || '').trim(),
            claim_description: (formData.get('claim_description') || '').trim(),
            claim_date: formData.get('claim_date'),
            policy_type: (formData.get('policy_type') || '').trim(),
            policyholder_age: parseInt(formData.get('policyholder_age')),
            claim_frequency: parseInt(formData.get('claim_frequency') || 0),
            years_as_customer: parseInt(formData.get('years_as_customer') || 1)
        };
        
        console.log('Parsed claim data:', claimData);
        
        // Client-side validation
        if (!claimData.policy_number || claimData.policy_number.trim() === '') {
            showMessage('Policy number is required', 'danger');
            return;
        }
        
        if (!claimData.claim_amount || isNaN(claimData.claim_amount) || claimData.claim_amount <= 0) {
            showMessage('Claim amount must be greater than 0', 'danger');
            return;
        }
        
        if (!claimData.claim_date) {
            showMessage('Claim date is required', 'danger');
            return;
        }
        
        if (!claimData.claim_reason) {
            showMessage('Claim reason is required', 'danger');
            return;
        }
        
        if (!claimData.policy_type) {
            showMessage('Policy type is required', 'danger');
            return;
        }
        
        if (!claimData.policyholder_age || isNaN(claimData.policyholder_age) || claimData.policyholder_age < 18 || claimData.policyholder_age > 120) {
            showMessage('Policyholder age must be between 18 and 120', 'danger');
            return;
        }
        
        console.log('✓ Client-side validation passed');
        
        // Submit claim
        try {
            const submitBtn = form.querySelector('button[type="submit"]');
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span> Submitting...';
            
            console.log('Submitting claim to API...');
            
            const response = await ClaimsService.submitClaim(claimData);
            
            console.log('API Response:', response);
            
            if (response && response.success && response.data) {
                const claimId = response.data.claim_id;
                showMessage('✓ Claim submitted successfully!', 'success');
                
                form.reset();
                
                setTimeout(() => {
                    window.location.href = `/decision_result.html?claim_id=${claimId}`;
                }, 2000);
            } else {
                const errorMsg = response?.message || response?.error || 'Failed to submit claim';
                console.error('Submission failed:', response);
                showMessage(errorMsg, 'danger');
            }
        } catch (error) {
            console.error('Claim submission error:', error);
            showMessage(error.message || 'Error submitting claim', 'danger');
        } finally {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = 'Submit Claim';
            }
        }
    });
    
    // ========================================================
    // REAL-TIME VALIDATION LISTENERS
    // ========================================================
    
    const claimAmountInput = document.getElementById('claim_amount');
    if (claimAmountInput) {
        claimAmountInput.addEventListener('input', function() {
            const value = parseFloat(this.value);
            if (value && value < 0) {
                this.value = '';
                showMessage('Claim amount cannot be negative', 'warning');
            }
        });
    }
    
    const ageInput = document.getElementById('policyholder_age');
    if (ageInput) {
        ageInput.addEventListener('input', function() {
            const value = parseInt(this.value);
            if (value < 18) {
                showMessage('Age must be at least 18', 'warning');
            } else if (value > 120) {
                showMessage('Please enter a valid age', 'warning');
            }
        });
    }
    
    console.log('=== Claim Form Initialization Complete ===');
});
