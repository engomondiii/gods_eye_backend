from django.db.models import Count, Sum, Avg, Q
from datetime import datetime, timedelta
from decimal import Decimal


def generate_attendance_report_data(school, start_date, end_date, filters=None):
    """
    Generate attendance report data
    
    Args:
        school: School object
        start_date: Start date
        end_date: End date
        filters: Optional filters dict
    
    Returns:
        dict with report data
    """
    from gods_eye_backend.attendance.models import AttendanceRecord
    
    queryset = AttendanceRecord.objects.filter(
        school=school,
        date__gte=start_date,
        date__lte=end_date
    )
    
    # Apply filters
    if filters:
        if filters.get('grade'):
            queryset = queryset.filter(student__current_grade=filters['grade'])
        if filters.get('stream'):
            queryset = queryset.filter(student__stream=filters['stream'])
        if filters.get('status'):
            queryset = queryset.filter(status=filters['status'])
    
    # Calculate statistics
    total_records = queryset.count()
    present = queryset.filter(status='present').count()
    absent = queryset.filter(status='absent').count()
    late = queryset.filter(status='late').count()
    excused = queryset.filter(status='excused').count()
    
    attendance_rate = (present / total_records * 100) if total_records > 0 else 0
    late_rate = (late / total_records * 100) if total_records > 0 else 0
    
    # By method
    by_method = {}
    methods = queryset.values('check_in_method').annotate(count=Count('id'))
    for method in methods:
        if method['check_in_method']:
            by_method[method['check_in_method']] = method['count']
    
    # By date
    by_date = {}
    dates = queryset.values('date').annotate(
        total=Count('id'),
        present_count=Count('id', filter=Q(status='present')),
        absent_count=Count('id', filter=Q(status='absent')),
        late_count=Count('id', filter=Q(status='late'))
    ).order_by('date')
    
    for date_data in dates:
        date_str = str(date_data['date'])
        by_date[date_str] = {
            'total': date_data['total'],
            'present': date_data['present_count'],
            'absent': date_data['absent_count'],
            'late': date_data['late_count'],
            'rate': (date_data['present_count'] / date_data['total'] * 100) if date_data['total'] > 0 else 0
        }
    
    # By grade
    by_grade = {}
    grades = queryset.values('student__current_grade').annotate(
        total=Count('id'),
        present_count=Count('id', filter=Q(status='present'))
    )
    
    for grade_data in grades:
        grade = grade_data['student__current_grade']
        total = grade_data['total']
        present_count = grade_data['present_count']
        by_grade[grade] = {
            'total': total,
            'present': present_count,
            'rate': (present_count / total * 100) if total > 0 else 0
        }
    
    return {
        'summary': {
            'total_records': total_records,
            'present': present,
            'absent': absent,
            'late': late,
            'excused': excused,
            'attendance_rate': round(attendance_rate, 2),
            'late_rate': round(late_rate, 2)
        },
        'by_method': by_method,
        'by_date': by_date,
        'by_grade': by_grade,
        'period': {
            'start_date': str(start_date),
            'end_date': str(end_date),
            'days': (end_date - start_date).days + 1
        }
    }


def generate_payment_report_data(school, start_date, end_date, filters=None):
    """
    Generate payment report data
    
    Args:
        school: School object
        start_date: Start date
        end_date: End date
        filters: Optional filters dict
    
    Returns:
        dict with report data
    """
    from gods_eye_backend.payments.models import PaymentRequest, Payment
    
    # Payment requests
    requests_queryset = PaymentRequest.objects.filter(
        school=school,
        created_at__date__gte=start_date,
        created_at__date__lte=end_date
    )
    
    # Apply filters
    if filters:
        if filters.get('status'):
            requests_queryset = requests_queryset.filter(status=filters['status'])
        if filters.get('term'):
            requests_queryset = requests_queryset.filter(term=filters['term'])
    
    # Calculate statistics
    total_requests = requests_queryset.count()
    pending = requests_queryset.filter(status='pending').count()
    partially_paid = requests_queryset.filter(status='partially_paid').count()
    paid = requests_queryset.filter(status='paid').count()
    overdue = requests_queryset.filter(status='overdue').count()
    
    total_expected = requests_queryset.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0')
    total_collected = requests_queryset.aggregate(Sum('amount_paid'))['amount_paid__sum'] or Decimal('0')
    total_outstanding = total_expected - total_collected
    
    collection_rate = (float(total_collected) / float(total_expected) * 100) if total_expected > 0 else 0
    
    # Payments
    payments_queryset = Payment.objects.filter(
        payment_request__school=school,
        created_at__date__gte=start_date,
        created_at__date__lte=end_date,
        status='completed'
    )
    
    # By method
    by_method = {}
    methods = payments_queryset.values('payment_method').annotate(
        count=Count('id'),
        total=Sum('amount')
    )
    for method in methods:
        by_method[method['payment_method']] = {
            'count': method['count'],
            'total': float(method['total'])
        }
    
    # By date
    by_date = {}
    dates = payments_queryset.values('created_at__date').annotate(
        count=Count('id'),
        total=Sum('amount')
    ).order_by('created_at__date')
    
    for date_data in dates:
        date_str = str(date_data['created_at__date'])
        by_date[date_str] = {
            'count': date_data['count'],
            'total': float(date_data['total'])
        }
    
    # Top payers
    top_payers = requests_queryset.filter(
        amount_paid__gt=0
    ).order_by('-amount_paid')[:10].values(
        'student__full_name',
        'student__admission_number',
        'total_amount',
        'amount_paid'
    )
    
    return {
        'summary': {
            'total_requests': total_requests,
            'pending': pending,
            'partially_paid': partially_paid,
            'paid': paid,
            'overdue': overdue,
            'total_expected': float(total_expected),
            'total_collected': float(total_collected),
            'total_outstanding': float(total_outstanding),
            'collection_rate': round(collection_rate, 2)
        },
        'by_method': by_method,
        'by_date': by_date,
        'top_payers': list(top_payers),
        'period': {
            'start_date': str(start_date),
            'end_date': str(end_date),
            'days': (end_date - start_date).days + 1
        }
    }


def generate_student_report_data(student, start_date, end_date):
    """
    Generate individual student report data
    
    Args:
        student: Student object
        start_date: Start date
        end_date: End date
    
    Returns:
        dict with report data
    """
    from gods_eye_backend.attendance.models import AttendanceRecord
    from gods_eye_backend.payments.models import PaymentRequest
    
    # Attendance data
    attendance_records = AttendanceRecord.objects.filter(
        student=student,
        date__gte=start_date,
        date__lte=end_date
    )
    
    total_days = attendance_records.count()
    present_days = attendance_records.filter(status='present').count()
    absent_days = attendance_records.filter(status='absent').count()
    late_days = attendance_records.filter(status='late').count()
    
    attendance_rate = (present_days / total_days * 100) if total_days > 0 else 0
    
    # Payment data
    payment_requests = PaymentRequest.objects.filter(
        student=student,
        created_at__date__gte=start_date,
        created_at__date__lte=end_date
    )
    
    total_fees = payment_requests.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0')
    total_paid = payment_requests.aggregate(Sum('amount_paid'))['amount_paid__sum'] or Decimal('0')
    balance = total_fees - total_paid
    
    return {
        'student': {
            'id': student.id,
            'name': student.full_name,
            'admission_number': student.admission_number,
            'grade': student.grade_and_stream,
            'photo': student.photo.url if student.photo else None
        },
        'attendance': {
            'total_days': total_days,
            'present': present_days,
            'absent': absent_days,
            'late': late_days,
            'attendance_rate': round(attendance_rate, 2)
        },
        'payments': {
            'total_fees': float(total_fees),
            'total_paid': float(total_paid),
            'balance': float(balance),
            'payment_requests': payment_requests.count()
        },
        'period': {
            'start_date': str(start_date),
            'end_date': str(end_date),
            'days': (end_date - start_date).days + 1
        }
    }


def generate_comprehensive_report_data(school, start_date, end_date):
    """
    Generate comprehensive school report
    
    Args:
        school: School object
        start_date: Start date
        end_date: End date
    
    Returns:
        dict with comprehensive report data
    """
    attendance_data = generate_attendance_report_data(school, start_date, end_date)
    payment_data = generate_payment_report_data(school, start_date, end_date)
    
    # Student statistics
    from gods_eye_backend.students.models import Student
    total_students = Student.objects.filter(school=school, is_active=True).count()
    
    # Guardian statistics
    from gods_eye_backend.guardians.models import Guardian
    students_with_guardians = Student.objects.filter(
        school=school,
        is_active=True,
        guardian_links__isnull=False
    ).distinct().count()
    
    # Teacher statistics
    from gods_eye_backend.teachers.models import Teacher
    total_teachers = Teacher.objects.filter(school=school, is_active=True).count()
    
    return {
        'school': {
            'id': school.id,
            'name': school.name,
            'nemis_code': school.nemis_code
        },
        'overview': {
            'total_students': total_students,
            'students_with_guardians': students_with_guardians,
            'total_teachers': total_teachers
        },
        'attendance': attendance_data,
        'payments': payment_data,
        'period': {
            'start_date': str(start_date),
            'end_date': str(end_date),
            'days': (end_date - start_date).days + 1
        }
    }