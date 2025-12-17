from django.db.models import Count, Sum, Avg, Q
from datetime import datetime, date, timedelta
from decimal import Decimal


def calculate_daily_analytics(school, target_date):
    """
    Calculate daily analytics for a school
    
    Args:
        school: School object
        target_date: Date to calculate analytics for
    
    Returns:
        dict with daily metrics
    """
    from gods_eye_backend.students.models import Student
    from gods_eye_backend.attendance.models import AttendanceRecord
    from gods_eye_backend.payments.models import PaymentRequest, Payment
    from gods_eye_backend.guardians.models import Guardian
    from gods_eye_backend.teachers.models import Teacher
    
    # Student metrics
    total_students = Student.objects.filter(school=school, is_active=True).count()
    active_students = total_students  # Can be refined based on last activity
    new_students = Student.objects.filter(
        school=school,
        created_at__date=target_date
    ).count()
    
    # Attendance metrics
    attendance_records = AttendanceRecord.objects.filter(
        school=school,
        date=target_date
    )
    
    attendance_count = attendance_records.count()
    present_count = attendance_records.filter(status='present').count()
    absent_count = attendance_records.filter(status='absent').count()
    late_count = attendance_records.filter(status='late').count()
    
    attendance_rate = (present_count / attendance_count * 100) if attendance_count > 0 else 0
    
    # Payment metrics
    payment_requests_created = PaymentRequest.objects.filter(
        school=school,
        created_at__date=target_date
    ).count()
    
    payments = Payment.objects.filter(
        payment_request__school=school,
        created_at__date=target_date,
        status='completed'
    )
    
    payments_received = payments.count()
    total_collected = payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    
    # Guardian metrics
    total_guardians = Guardian.objects.filter(
        student_links__student__school=school
    ).distinct().count()
    
    # Teacher metrics
    total_teachers = Teacher.objects.filter(school=school, is_active=True).count()
    
    return {
        'school': school,
        'date': target_date,
        'total_students': total_students,
        'active_students': active_students,
        'new_students': new_students,
        'attendance_records': attendance_count,
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
        'attendance_rate': round(attendance_rate, 2),
        'payment_requests_created': payment_requests_created,
        'payments_received': payments_received,
        'total_collected': total_collected,
        'total_guardians': total_guardians,
        'active_guardians': total_guardians,
        'total_teachers': total_teachers,
        'active_teachers': total_teachers
    }


def calculate_dashboard_metrics(school):
    """
    Calculate real-time dashboard metrics
    
    Args:
        school: School object
    
    Returns:
        dict with dashboard metrics
    """
    from gods_eye_backend.students.models import Student
    from gods_eye_backend.teachers.models import Teacher
    from gods_eye_backend.guardians.models import Guardian
    from gods_eye_backend.attendance.models import AttendanceRecord
    from gods_eye_backend.payments.models import Payment, PaymentRequest
    
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    
    # Current counts
    total_students = Student.objects.filter(school=school, is_active=True).count()
    total_teachers = Teacher.objects.filter(school=school, is_active=True).count()
    total_guardians = Guardian.objects.filter(
        student_links__student__school=school
    ).distinct().count()
    
    # Today's attendance
    today_attendance = AttendanceRecord.objects.filter(
        school=school,
        date=today
    )
    
    today_total = today_attendance.count()
    today_present = today_attendance.filter(status='present').count()
    today_absent = today_attendance.filter(status='absent').count()
    today_late = today_attendance.filter(status='late').count()
    today_attendance_rate = (today_present / today_total * 100) if today_total > 0 else 0
    
    # This week
    week_attendance = AttendanceRecord.objects.filter(
        school=school,
        date__gte=week_start,
        date__lte=today
    )
    
    week_total = week_attendance.count()
    week_present = week_attendance.filter(status='present').count()
    week_attendance_rate = (week_present / week_total * 100) if week_total > 0 else 0
    
    week_payments = Payment.objects.filter(
        payment_request__school=school,
        created_at__date__gte=week_start,
        created_at__date__lte=today,
        status='completed'
    )
    week_collected = week_payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    
    # This month
    month_attendance = AttendanceRecord.objects.filter(
        school=school,
        date__gte=month_start,
        date__lte=today
    )
    
    month_total = month_attendance.count()
    month_present = month_attendance.filter(status='present').count()
    month_attendance_rate = (month_present / month_total * 100) if month_total > 0 else 0
    
    month_payments = Payment.objects.filter(
        payment_request__school=school,
        created_at__date__gte=month_start,
        created_at__date__lte=today,
        status='completed'
    )
    month_collected = month_payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    
    month_requests = PaymentRequest.objects.filter(
        school=school,
        created_at__date__gte=month_start,
        created_at__date__lte=today
    )
    month_expected = month_requests.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0')
    month_outstanding = month_expected - month_collected
    
    # Attendance trend (last 7 days)
    attendance_trend = []
    for i in range(6, -1, -1):
        trend_date = today - timedelta(days=i)
        day_attendance = AttendanceRecord.objects.filter(
            school=school,
            date=trend_date
        )
        
        day_total = day_attendance.count()
        day_present = day_attendance.filter(status='present').count()
        day_absent = day_attendance.filter(status='absent').count()
        day_late = day_attendance.filter(status='late').count()
        day_rate = (day_present / day_total * 100) if day_total > 0 else 0
        
        attendance_trend.append({
            'date': str(trend_date),
            'total': day_total,
            'present': day_present,
            'absent': day_absent,
            'late': day_late,
            'rate': round(day_rate, 2)
        })
    
    # Payment trend (last 7 days)
    payment_trend = []
    for i in range(6, -1, -1):
        trend_date = today - timedelta(days=i)
        day_payments = Payment.objects.filter(
            payment_request__school=school,
            created_at__date=trend_date,
            status='completed'
        )
        
        day_collected = day_payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
        day_count = day_payments.count()
        
        payment_trend.append({
            'date': str(trend_date),
            'collected': float(day_collected),
            'count': day_count
        })
    
    return {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_guardians': total_guardians,
        'today_attendance_rate': round(today_attendance_rate, 2),
        'today_present': today_present,
        'today_absent': today_absent,
        'today_late': today_late,
        'week_attendance_rate': round(week_attendance_rate, 2),
        'week_collected': float(week_collected),
        'month_attendance_rate': round(month_attendance_rate, 2),
        'month_collected': float(month_collected),
        'month_outstanding': float(month_outstanding),
        'attendance_trend': attendance_trend,
        'payment_trend': payment_trend
    }


def calculate_comparative_analytics(school, period_type='week'):
    """
    Calculate comparative analytics (current vs previous period)
    
    Args:
        school: School object
        period_type: 'week', 'month', or 'year'
    
    Returns:
        dict with comparative metrics
    """
    from gods_eye_backend.attendance.models import AttendanceRecord
    from gods_eye_backend.payments.models import Payment
    
    today = date.today()
    
    if period_type == 'week':
        # This week
        current_start = today - timedelta(days=today.weekday())
        current_end = today
        
        # Last week
        previous_start = current_start - timedelta(days=7)
        previous_end = current_start - timedelta(days=1)
        
    elif period_type == 'month':
        # This month
        current_start = today.replace(day=1)
        current_end = today
        
        # Last month
        if current_start.month == 1:
            previous_start = current_start.replace(year=current_start.year-1, month=12, day=1)
        else:
            previous_start = current_start.replace(month=current_start.month-1, day=1)
        
        previous_end = current_start - timedelta(days=1)
    
    else:  # year
        # This year
        current_start = today.replace(month=1, day=1)
        current_end = today
        
        # Last year
        previous_start = current_start.replace(year=current_start.year-1)
        previous_end = current_start - timedelta(days=1)
    
    # Current period
    current_attendance = AttendanceRecord.objects.filter(
        school=school,
        date__gte=current_start,
        date__lte=current_end
    )
    
    current_total = current_attendance.count()
    current_present = current_attendance.filter(status='present').count()
    current_rate = (current_present / current_total * 100) if current_total > 0 else 0
    
    current_payments = Payment.objects.filter(
        payment_request__school=school,
        created_at__date__gte=current_start,
        created_at__date__lte=current_end,
        status='completed'
    )
    current_collected = current_payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    
    # Previous period
    previous_attendance = AttendanceRecord.objects.filter(
        school=school,
        date__gte=previous_start,
        date__lte=previous_end
    )
    
    previous_total = previous_attendance.count()
    previous_present = previous_attendance.filter(status='present').count()
    previous_rate = (previous_present / previous_total * 100) if previous_total > 0 else 0
    
    previous_payments = Payment.objects.filter(
        payment_request__school=school,
        created_at__date__gte=previous_start,
        created_at__date__lte=previous_end,
        status='completed'
    )
    previous_collected = previous_payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
    
    # Calculate changes
    attendance_change = current_rate - previous_rate
    payment_change = float(current_collected) - float(previous_collected)
    payment_change_pct = (payment_change / float(previous_collected) * 100) if previous_collected > 0 else 0
    
    return {
        'current_period': {
            'start': str(current_start),
            'end': str(current_end),
            'attendance_rate': round(current_rate, 2),
            'total_collected': float(current_collected),
            'payment_count': current_payments.count()
        },
        'previous_period': {
            'start': str(previous_start),
            'end': str(previous_end),
            'attendance_rate': round(previous_rate, 2),
            'total_collected': float(previous_collected),
            'payment_count': previous_payments.count()
        },
        'comparison': {
            'attendance_change': round(attendance_change, 2),
            'attendance_trend': 'up' if attendance_change > 0 else 'down' if attendance_change < 0 else 'stable',
            'payment_change': round(payment_change, 2),
            'payment_change_percentage': round(payment_change_pct, 2),
            'payment_trend': 'up' if payment_change > 0 else 'down' if payment_change < 0 else 'stable'
        }
    }


def get_top_performers(school, metric='attendance', limit=10):
    """
    Get top performing students
    
    Args:
        school: School object
        metric: 'attendance' or 'payment'
        limit: Number of results
    
    Returns:
        list of top performers
    """
    from gods_eye_backend.students.models import Student
    from gods_eye_backend.attendance.models import AttendanceRecord
    from gods_eye_backend.payments.models import PaymentRequest
    
    if metric == 'attendance':
        # Get students with best attendance
        students = Student.objects.filter(school=school, is_active=True)
        
        top_students = []
        for student in students:
            total = AttendanceRecord.objects.filter(student=student).count()
            present = AttendanceRecord.objects.filter(
                student=student,
                status='present'
            ).count()
            
            if total > 0:
                rate = (present / total * 100)
                top_students.append({
                    'student_id': student.id,
                    'student_name': student.full_name,
                    'admission_number': student.admission_number,
                    'grade': student.grade_and_stream,
                    'total_days': total,
                    'present_days': present,
                    'attendance_rate': round(rate, 2)
                })
        
        # Sort by attendance rate
        top_students.sort(key=lambda x: x['attendance_rate'], reverse=True)
        return top_students[:limit]
    
    else:  # payment
        # Get students with best payment records
        payment_requests = PaymentRequest.objects.filter(
            school=school,
            status='paid'
        ).select_related('student').order_by('-amount_paid')[:limit]
        
        return [{
            'student_id': pr.student.id,
            'student_name': pr.student.full_name,
            'admission_number': pr.student.admission_number,
            'grade': pr.student.grade_and_stream,
            'total_paid': float(pr.amount_paid)
        } for pr in payment_requests]