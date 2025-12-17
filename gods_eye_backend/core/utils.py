from datetime import datetime, date
import random
import string

def calculate_age(date_of_birth):
    """Calculate age from date of birth"""
    today = date.today()
    age = today.year - date_of_birth.year
    if today.month < date_of_birth.month or (today.month == date_of_birth.month and today.day < date_of_birth.day):
        age -= 1
    return age

def generate_unique_code(length=6):
    """Generate a random alphanumeric code"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def generate_numeric_code(length=6):
    """Generate a random numeric code"""
    return ''.join(random.choices(string.digits, k=length))

def format_kenyan_phone(phone):
    """Format phone number to +254XXXXXXXXX"""
    phone = phone.strip().replace(' ', '').replace('-', '')
    if phone.startswith('0'):
        phone = '+254' + phone[1:]
    elif phone.startswith('254'):
        phone = '+' + phone
    elif not phone.startswith('+'):
        phone = '+254' + phone
    return phone