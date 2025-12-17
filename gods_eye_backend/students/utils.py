from django.db.models import Count, Avg, Q
from gods_eye_backend.students.models import Student, GuardianStudentLink
from datetime import date


def generate_admission_number(school):
    """
    Generate next admission number for a school
    
    Format: {NEMIS_PREFIX}-{SEQUENTIAL_NUMBER}
    Example: 0012-001, 0012-002, etc.
    
    Args:
        school: School object
    
    Returns:
        str: Generated admission number
    """
    # Get the school's NEMIS code prefix (first 4 digits)
    nemis_prefix = school.nemis_code[:4]
    
    # Get last student for this school
    last_student = Student.objects.filter(school=school).order_by('-admission_number').first()
    
    if not last_student or not last_student.admission_number:
        # First student in the school
        return f"{nemis_prefix}-001"
    
    try:
        # Extract the number part
        last_number = int(last_student.admission_number.split('-')[-1])
        next_number = last_number + 1
        return f"{nemis_prefix}-{next_number:03d}"
    except (ValueError, IndexError):
        # If parsing fails, start from 001
        return f"{nemis_prefix}-001"


def get_student_statistics(queryset):
    """
    Calculate comprehensive student statistics
    
    Args:
        queryset: Student queryset to analyze
    
    Returns:
        dict: Statistics data
    """
    total_students = queryset.count()
    active_students = queryset.filter(is_active=True).count()
    inactive_students = queryset.filter(is_active=False).count()
    
    # Students by grade
    students_by_grade = {}
    grade_counts = queryset.values('current_grade').annotate(
        count=Count('id')
    ).order_by('current_grade')
    
    for item in grade_counts:
        grade_code = item['current_grade']
        # Get display name
        try:
            grade_display = dict(Student._meta.get_field('current_grade').choices).get(
                grade_code, grade_code
            )
        except:
            grade_display = grade_code
        students_by_grade[grade_display] = item['count']
    
    # Students by gender
    students_by_gender = {}
    gender_counts = queryset.values('gender').annotate(count=Count('id'))
    
    for item in gender_counts:
        gender_code = item['gender']
        # Get display name
        try:
            gender_display = dict(Student._meta.get_field('gender').choices).get(
                gender_code, gender_code
            )
        except:
            gender_display = gender_code
        students_by_gender[gender_display] = item['count']
    
    # Students with/without guardians
    students_with_guardians = queryset.filter(
        guardian_links__isnull=False
    ).distinct().count()
    students_without_guardians = total_students - students_with_guardians
    
    # Average age
    ages = []
    for student in queryset:
        try:
            ages.append(student.age)
        except:
            pass
    
    average_age = sum(ages) / len(ages) if ages else 0
    
    return {
        'total_students': total_students,
        'active_students': active_students,
        'inactive_students': inactive_students,
        'students_by_grade': students_by_grade,
        'students_by_gender': students_by_gender,
        'students_with_guardians': students_with_guardians,
        'students_without_guardians': students_without_guardians,
        'average_age': round(average_age, 1)
    }


def get_students_by_class(school, grade, stream=None):
    """
    Get all students in a specific class
    
    Args:
        school: School object or ID
        grade: Grade code (e.g., 'grade_5')
        stream: Optional stream (e.g., 'Red')
    
    Returns:
        QuerySet: Students in the class
    """
    queryset = Student.objects.filter(
        school=school,
        current_grade=grade,
        is_active=True
    )
    
    if stream:
        queryset = queryset.filter(stream=stream)
    
    return queryset.order_by('first_name', 'last_name')


def get_students_without_guardians(school=None):
    """
    Get students who don't have any guardians linked
    
    Args:
        school: Optional school to filter by
    
    Returns:
        QuerySet: Students without guardians
    """
    queryset = Student.objects.filter(
        guardian_links__isnull=True,
        is_active=True
    )
    
    if school:
        queryset = queryset.filter(school=school)
    
    return queryset.order_by('current_grade', 'first_name')


def get_students_by_house(school, house_name):
    """
    Get all students in a specific house
    
    Args:
        school: School object or ID
        house_name: House name
    
    Returns:
        QuerySet: Students in the house
    """
    return Student.objects.filter(
        school=school,
        house_name=house_name,
        is_active=True
    ).order_by('current_grade', 'first_name')


def bulk_update_student_term(school, old_term, new_term):
    """
    Bulk update students from one term to another
    
    Args:
        school: School object or ID
        old_term: Current term code
        new_term: New term code
    
    Returns:
        int: Number of students updated
    """
    updated = Student.objects.filter(
        school=school,
        current_term=old_term,
        is_active=True
    ).update(current_term=new_term)
    
    return updated


def get_students_by_age_range(school, min_age, max_age):
    """
    Get students within a specific age range
    
    Args:
        school: School object or ID
        min_age: Minimum age
        max_age: Maximum age
    
    Returns:
        list: Students within age range
    """
    from datetime import date, timedelta
    
    # Calculate date ranges
    today = date.today()
    max_dob = today - timedelta(days=min_age * 365.25)
    min_dob = today - timedelta(days=max_age * 365.25)
    
    return Student.objects.filter(
        school=school,
        date_of_birth__gte=min_dob,
        date_of_birth__lte=max_dob,
        is_active=True
    ).order_by('date_of_birth')


def get_guardian_student_summary(guardian):
    """
    Get summary of students linked to a guardian
    
    Args:
        guardian: Guardian object
    
    Returns:
        dict: Summary data
    """
    links = GuardianStudentLink.objects.filter(guardian=guardian).select_related('student')
    
    students = []
    for link in links:
        students.append({
            'id': link.student.id,
            'name': link.student.full_name,
            'admission_number': link.student.admission_number,
            'grade': link.student.get_current_grade_display(),
            'stream': link.student.stream,
            'school': link.student.school.name,
            'relationship': link.get_relationship_display(),
            'is_primary': link.is_primary,
            'photo': link.student.photo.url if link.student.photo else None
        })
    
    return {
        'guardian': guardian.user.get_full_name(),
        'total_students': len(students),
        'students': students
    }