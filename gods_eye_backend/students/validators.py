from django.core.exceptions import ValidationError
from gods_eye_backend.students.models import Student


def validate_upi_uniqueness(upi_number, student_id=None):
    """
    Validate UPI number is unique globally
    
    Args:
        upi_number: UPI number to validate
        student_id: Optional student ID to exclude (for updates)
    
    Returns:
        bool: True if valid
    
    Raises:
        ValidationError: If UPI already exists
    """
    queryset = Student.objects.filter(upi_number=upi_number)
    if student_id:
        queryset = queryset.exclude(id=student_id)
    
    if queryset.exists():
        raise ValidationError(
            f'A student with UPI number {upi_number} already exists'
        )
    return True


def validate_admission_number_uniqueness(school, admission_number, student_id=None):
    """
    Validate admission number is unique within a school
    
    Args:
        school: School object or ID
        admission_number: Admission number to validate
        student_id: Optional student ID to exclude (for updates)
    
    Returns:
        bool: True if valid
    
    Raises:
        ValidationError: If admission number already exists in the school
    """
    queryset = Student.objects.filter(school=school, admission_number=admission_number)
    if student_id:
        queryset = queryset.exclude(id=student_id)
    
    if queryset.exists():
        raise ValidationError(
            f'A student with admission number {admission_number} already exists in this school'
        )
    return True


def validate_birth_certificate_format(birth_certificate_number):
    """
    Validate birth certificate number format
    
    Args:
        birth_certificate_number: Birth certificate number to validate
    
    Returns:
        bool: True if valid
    
    Raises:
        ValidationError: If format is invalid
    """
    if not birth_certificate_number.isdigit():
        raise ValidationError('Birth certificate number must contain only digits')
    
    if len(birth_certificate_number) < 6 or len(birth_certificate_number) > 10:
        raise ValidationError('Birth certificate number must be between 6 and 10 digits')
    
    return True


def validate_student_age(date_of_birth):
    """
    Validate student age is between 3 and 25 years
    
    Args:
        date_of_birth: Student's date of birth
    
    Returns:
        bool: True if valid
    
    Raises:
        ValidationError: If age is out of range
    """
    from gods_eye_backend.core.utils import calculate_age
    
    age = calculate_age(date_of_birth)
    
    if age < 3:
        raise ValidationError('Student must be at least 3 years old')
    
    if age > 25:
        raise ValidationError('Student age cannot exceed 25 years')
    
    return True


def validate_max_guardians(student):
    """
    Validate student doesn't have more than 5 guardians
    
    Args:
        student: Student object
    
    Returns:
        bool: True if valid
    
    Raises:
        ValidationError: If student already has 5 guardians
    """
    from gods_eye_backend.students.models import GuardianStudentLink
    
    guardian_count = GuardianStudentLink.objects.filter(student=student).count()
    
    if guardian_count >= 5:
        raise ValidationError(
            f'Student {student.full_name} already has the maximum of 5 guardians. '
            f'Please remove an existing guardian before adding a new one.'
        )
    
    return True