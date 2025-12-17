from celery import shared_task
from django.utils import timezone
from datetime import date, timedelta
from gods_eye_backend.attendance.models import AttendanceRecord
from gods_eye_backend.students.models import Student


@shared_task
def auto_mark_absent_students():
    """
    Celery task to automatically mark absent students at 4 PM daily
    Runs daily at 4:00 PM
    """
    today = date.today()
    
    # Get all active students
    active_students = Student.objects.filter(is_active=True)
    
    marked_count = 0
    
    for student in active_students:
        # Check if attendance already exists for today
        attendance_exists = AttendanceRecord.objects.filter(
            student=student,
            date=today
        ).exists()
        
        if not attendance_exists:
            # Mark as absent
            AttendanceRecord.objects.create(
                student=student,
                school=student.school,
                date=today,
                status='absent',
                check_in_method='manual',
                notes='Auto-marked absent by system',
                academic_year=student.school.settings.academic_year,
                term=student.school.settings.current_term
            )
            marked_count += 1
    
    return f'Auto-marked {marked_count} students as absent for {today}'


@shared_task
def send_absent_notifications():
    """
    Send notifications to guardians for absent students
    Runs daily at 5:00 PM
    """
    from gods_eye_backend.notifications.utils import send_attendance_notification
    
    today = date.today()
    
    # Get today's absent records
    absent_records = AttendanceRecord.objects.filter(
        date=today,
        status='absent'
    ).select_related('student')
    
    notification_count = 0
    
    for record in absent_records:
        # Send notification to all guardians
        guardians = record.student.guardian_links.all()
        
        for link in guardians:
            try:
                send_attendance_notification(
                    guardian=link.guardian,
                    student=record.student,
                    attendance_record=record
                )
                notification_count += 1
            except Exception as e:
                print(f"Failed to send notification: {e}")
    
    return f'Sent {notification_count} absence notifications for {today}'