import re
import logging

logger = logging.getLogger(__name__)

class Validators:
    """Input validation utilities"""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength
        Requirements:
        - At least 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
        - At least one special character
        """
        if len(password) < 8:
            return False, "Password must be at least 8 characters"
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain uppercase letter"
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain lowercase letter"
        
        if not re.search(r'\d', password):
            return False, "Password must contain digit"
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain special character"
        
        return True, "Password is valid"
    
    @staticmethod
    def validate_claim_amount(amount):
        """Validate claim amount"""
        try:
            amount = float(amount)
            if amount <= 0:
                return False, "Claim amount must be positive"
            if amount > 999999.99:
                return False, "Claim amount exceeds maximum limit"
            return True, "Amount is valid"
        except (ValueError, TypeError):
            return False, "Claim amount must be a number"
    
    @staticmethod
    def validate_username(username):
        """Validate username format"""
        if len(username) < 3 or len(username) > 50:
            return False, "Username must be 3-50 characters"
        
        if not re.match(r'^[a-zA-Z0-9_.-]+$', username):
            return False, "Username can only contain letters, numbers, underscore, dot, dash"
        
        return True, "Username is valid"
    
    @staticmethod
    def validate_policy_number(policy_number):
        """Validate policy number format"""
        # Policy number should not be empty and should be alphanumeric with hyphens
        if not policy_number or not re.match(r'^[A-Z0-9-]+$', policy_number):
            return False, "Invalid policy number format"
        if len(policy_number) < 5:
            return False, "Policy number must be at least 5 characters"
        return True, "Policy number is valid"
    
    @staticmethod
    def validate_claim_reason(reason):
        """Validate claim reason"""
        valid_reasons = [
            'accident', 'theft', 'vandalism', 'fire', 'flood', 'damage',
            'medical_expense', 'surgery', 'emergency', 'prescription',
            'dental_procedure', 'vision_care',
            'illness', 'injury', 'hospitalization',
            'property_damage', 'water_damage', 'storm_damage',
            'theft_burglary', 'break_in'
        ]
        
        reason_lower = reason.lower().replace(' ', '_')
        if reason_lower not in valid_reasons:
            return False, f"Invalid claim reason. Valid options: accident, theft, vandalism, fire, flood, damage, medical_expense, surgery, illness, injury, property_damage"
        return True, "Reason is valid"
    
    @staticmethod
    def validate_age(age):
        """Validate policyholder age"""
        try:
            age = int(age)
            if age < 18 or age > 120:
                return False, "Age must be between 18 and 120"
            return True, "Age is valid"
        except (ValueError, TypeError):
            return False, "Age must be a number"
    
    @staticmethod
    def validate_policy_type(policy_type):
        """Validate policy type"""
        valid_types = ['Auto', 'Health', 'Home', 'Dental', 'Travel', 'Life']
        if policy_type not in valid_types:
            return False, f"Invalid policy type. Valid options: {', '.join(valid_types)}"
        return True, "Policy type is valid"
    
    @staticmethod
    def sanitize_input(data):
        """Sanitize string input"""
        if isinstance(data, str):
            # Remove leading/trailing whitespace
            data = data.strip()
            # Remove potentially harmful characters
            data = re.sub(r'[<>\"\'%;()&+]', '', data)
        return data
    
    @staticmethod
    def validate_claim_data(claim_data):
        """Validate complete claim data"""
        errors = {}
        
        # Validate required fields
        required_fields = ['policy_number', 'claim_amount', 'claim_reason', 'claim_date']
        for field in required_fields:
            if field not in claim_data or not claim_data[field]:
                errors[field] = f"{field} is required"
        
        # Validate policy number
        if 'policy_number' in claim_data:
            is_valid, message = Validators.validate_policy_number(claim_data['policy_number'])
            if not is_valid:
                errors['policy_number'] = message
        
        # Validate claim amount
        if 'claim_amount' in claim_data:
            is_valid, message = Validators.validate_claim_amount(claim_data['claim_amount'])
            if not is_valid:
                errors['claim_amount'] = message
        
        # Validate claim reason
        if 'claim_reason' in claim_data:
            is_valid, message = Validators.validate_claim_reason(claim_data['claim_reason'])
            if not is_valid:
                errors['claim_reason'] = message
        
        # Validate policy type if provided
        if 'policy_type' in claim_data and claim_data['policy_type']:
            is_valid, message = Validators.validate_policy_type(claim_data['policy_type'])
            if not is_valid:
                errors['policy_type'] = message
        
        # Validate age if provided
        if 'policyholder_age' in claim_data and claim_data['policyholder_age']:
            is_valid, message = Validators.validate_age(claim_data['policyholder_age'])
            if not is_valid:
                errors['policyholder_age'] = message
        
        return len(errors) == 0, errors
