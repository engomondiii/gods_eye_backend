import re
from django.core.exceptions import ValidationError

def validate_kenyan_phone(value):
    """Validate Kenyan phone number format"""
    pattern = r'^\+254[17]\d{8}$'
    if not re.match(pattern, value):
        raise ValidationError('Phone number must be in format +254XXXXXXXXX')
    return value

def validate_upi_number(value):
    """Validate UPI number (10+ characters)"""
    if len(value) < 10:
        raise ValidationError('UPI number must be at least 10 characters')
    return value

def validate_birth_certificate(value):
    """Validate birth certificate number (6-10 digits)"""
    if not value.isdigit() or len(value) < 6 or len(value) > 10:
        raise ValidationError('Birth certificate must be 6-10 digits')
    return value

def validate_nemis_code(value):
    """Validate NEMIS code (9 digits)"""
    if not value.isdigit() or len(value) != 9:
        raise ValidationError('NEMIS code must be exactly 9 digits')
    return value