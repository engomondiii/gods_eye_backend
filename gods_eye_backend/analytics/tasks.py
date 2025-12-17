from celery import shared_task
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal
from gods_eye_backend.analytics.models import DailyAnalytics, WeeklyAnalytics, MonthlyAnalytics
from gods_eye_backend.analytics.utils import calculate_daily_analytics


@shared_task
def compute_daily_analytics():
    """
    Celery task to compute daily analytics for all schools
    Runs daily at 2:00 AM
    """
    from gods_eye_backend.schools.models import School
    
    yesterday = date.today() - timedelta(days=1)
    
    schools = School.objects.filter(is_active=True)
    computed_count = 0
    
    for school in schools:
        try:
            # Calculate analytics
            analytics_data = calculate_daily_analytics(school, yesterday)
            
            # Create or update daily analytics
            daily_analytics, created = DailyAnalytics.objects.update_or_create(
                school=school,
                date=yesterday,
                defaults=analytics_data
            )
            
            computed_count += 1
            
        except Exception as e:
            print(f"Failed to compute daily analytics for {school.name}: {e}")
    
    return f'Computed daily analytics for {computed_count} schools'


@shared_task
def compute_weekly_analytics():
    """
    Celery task to compute weekly analytics for all schools
    Runs weekly on Monday at 3:00 AM
    """
    from gods_eye_backend.schools.models import School
    from gods_eye_backend.attendance.models import AttendanceRecord
    from gods_eye_backend.payments.models import Payment, PaymentRequest
    from gods_eye_backend.qrcodes.models import QRCodeScanLog
    from gods_eye_backend.biometrics.models import BiometricScanLog
    from gods_eye_backend.otc.models import OneTimeCode
    
    today = date.today()
    week_end = today - timedelta(days=1)  # Yesterday
    week_start = week_end - timedelta(days=6)  # 7 days ago
    year = week_end.year
    week_number = week_end.isocalendar()[1]
    
    schools = School.objects.filter(is_active=True)
    computed_count = 0
    
    for school in schools:
        try:
            # Attendance metrics
            week_attendance = AttendanceRecord.objects.filter(
                school=school,
                date__gte=week_start,
                date__lte=week_end
            )
            
            total_records = week_attendance.count()
            total_present = week_attendance.filter(status='present').count()
            total_absent = week_attendance.filter(status='absent').count()
            total_late = week_attendance.filter(status='late').count()
            
            avg_attendance_rate = (total_present / total_records * 100) if total_records > 0 else 0
            
            # Payment metrics
            week_requests = PaymentRequest.objects.filter(
                school=school,
                created_at__date__gte=week_start,
                created_at__date__lte=week_end
            )
            
            week_payments = Payment.objects.filter(
                payment_request__school=school,
                created_at__date__gte=week_start,
                created_at__date__lte=week_end,
                status='completed'
            )
            
            total_expected = week_requests.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0')
            total_collected = week_payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
            collection_rate = (float(total_collected) / float(total_expected) * 100) if total_expected > 0 else 0
            
            # Engagement metrics
            qr_scans = QRCodeScanLog.objects.filter(
                qr_code__student__school=school,
                scanned_at__date__gte=week_start,
                scanned_at__date__lte=week_end,
                success=True
            ).count()
            
            biometric_scans = BiometricScanLog.objects.filter(
                student__school=school,
                scanned_at__date__gte=week_start,
                scanned_at__date__lte=week_end,
                success=True
            ).count()
            
            otc_used = OneTimeCode.objects.filter(
                student__school=school,
                used_at__date__gte=week_start,
                used_at__date__lte=week_end,
                is_used=True
            ).count()
            
            manual_entries = AttendanceRecord.objects.filter(
                school=school,
                date__gte=week_start,
                date__lte=week_end,
                check_in_method='manual'
            ).count()
            
            # Create or update weekly analytics
            WeeklyAnalytics.objects.update_or_create(
                school=school,
                year=year,
                week_number=week_number,
                defaults={
                    'week_start': week_start,
                    'week_end': week_end,
                    'avg_attendance_rate': round(avg_attendance_rate, 2),
                    'total_present': total_present,
                    'total_absent': total_absent,
                    'total_late': total_late,
                    'total_collected': total_collected,
                    'payment_requests_count': week_requests.count(),
                    'payments_count': week_payments.count(),
                    'collection_rate': round(collection_rate, 2),
                    'qr_scans': qr_scans,
                    'biometric_scans': biometric_scans,
                    'otc_used': otc_used,
                    'manual_entries': manual_entries
                }
            )
            
            computed_count += 1
            
        except Exception as e:
            print(f"Failed to compute weekly analytics for {school.name}: {e}")
    
    return f'Computed weekly analytics for {computed_count} schools'


from django.db.models import Sum


@shared_task
def compute_monthly_analytics():
    """
    Celery task to compute monthly analytics for all schools
    Runs monthly on the 1st at 4:00 AM
    """
    from gods_eye_backend.schools.models import School
    from gods_eye_backend.students.models import Student
    from gods_eye_backend.attendance.models import AttendanceRecord
    from gods_eye_backend.payments.models import Payment, PaymentRequest
    from gods_eye_backend.notifications.models import Notification
    import calendar
    
    today = date.today()
    
    # Last month
    if today.month == 1:
        month = 12
        year = today.year - 1
    else:
        month = today.month - 1
        year = today.year
    
    month_name = calendar.month_name[month]
    
    # First and last day of last month
    month_start = date(year, month, 1)
    last_day = calendar.monthrange(year, month)[1]
    month_end = date(year, month, last_day)
    
    schools = School.objects.filter(is_active=True)
    computed_count = 0
    
    for school in schools:
        try:
            # Student metrics
            total_students = Student.objects.filter(
                school=school,
                is_active=True
            ).count()
            
            new_students = Student.objects.filter(
                school=school,
                created_at__date__gte=month_start,
                created_at__date__lte=month_end
            ).count()
            
            students_with_guardians = Student.objects.filter(
                school=school,
                is_active=True,
                guardian_links__isnull=False
            ).distinct().count()
            
            # Attendance metrics
            month_attendance = AttendanceRecord.objects.filter(
                school=school,
                date__gte=month_start,
                date__lte=month_end
            )
            
            total_records = month_attendance.count()
            total_present = month_attendance.filter(status='present').count()
            total_absent = month_attendance.filter(status='absent').count()
            total_late = month_attendance.filter(status='late').count()
            
            avg_attendance_rate = (total_present / total_records * 100) if total_records > 0 else 0
            
            # Count unique school days
            total_school_days = month_attendance.values('date').distinct().count()
            
            # Payment metrics
            month_requests = PaymentRequest.objects.filter(
                school=school,
                created_at__date__gte=month_start,
                created_at__date__lte=month_end
            )
            
            month_payments = Payment.objects.filter(
                payment_request__school=school,
                created_at__date__gte=month_start,
                created_at__date__lte=month_end,
                status='completed'
            )
            
            total_expected = month_requests.aggregate(Sum('total_amount'))['total_amount__sum'] or Decimal('0')
            total_collected = month_payments.aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
            total_outstanding = total_expected - total_collected
            collection_rate = (float(total_collected) / float(total_expected) * 100) if total_expected > 0 else 0
            
            # Notification metrics
            month_notifications = Notification.objects.filter(
                recipient__school=school,
                created_at__date__gte=month_start,
                created_at__date__lte=month_end
            )
            
            notifications_sent = month_notifications.count()
            emails_sent = month_notifications.filter(email_sent=True).count()
            sms_sent = month_notifications.filter(sms_sent=True).count()
            
            # Create or update monthly analytics
            MonthlyAnalytics.objects.update_or_create(
                school=school,
                year=year,
                month=month,
                defaults={
                    'month_name': month_name,
                    'total_students': total_students,
                    'new_students': new_students,
                    'students_with_guardians': students_with_guardians,
                    'avg_attendance_rate': round(avg_attendance_rate, 2),
                    'total_school_days': total_school_days,
                    'total_present': total_present,
                    'total_absent': total_absent,
                    'total_late': total_late,
                    'total_expected': total_expected,
                    'total_collected': total_collected,
                    'total_outstanding': total_outstanding,
                    'collection_rate': round(collection_rate, 2),
                    'notifications_sent': notifications_sent,
                    'emails_sent': emails_sent,
                    'sms_sent': sms_sent
                }
            )
            
            computed_count += 1
            
        except Exception as e:
            print(f"Failed to compute monthly analytics for {school.name}: {e}")
    
    return f'Computed monthly analytics for {computed_count} schools'


@shared_task
def cleanup_analytics_cache():
    """
    Celery task to cleanup expired analytics cache
    Runs every hour
    """
    from gods_eye_backend.analytics.models import AnalyticsCache
    
    deleted_count = AnalyticsCache.objects.filter(
        expires_at__lt=timezone.now()
    ).delete()[0]
    
    return f'Deleted {deleted_count} expired cache entries'