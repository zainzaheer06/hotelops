
# =============================================================================
# app/utils/validators.py
# =============================================================================

import re
from email_validator import validate_email as email_validate, EmailNotValidError

def validate_email(email):
    """Validate email format"""
    try:
        email_validate(email)
        return True
    except EmailNotValidError:
        return False

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False
    
    # Check for at least one digit, one letter
    if not re.search(r'[A-Za-z]', password) or not re.search(r'\d', password):
        return False
    
    return True

def validate_phone(phone):
    """Validate phone number format"""
    phone_pattern = r'^\+?[\d\s\-\(\)]{10,}$'
    return bool(re.match(phone_pattern, phone))
