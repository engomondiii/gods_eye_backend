from django.db.models.signals import post_save
from django.dispatch import receiver
from gods_eye_backend.attendance.models import AttendanceRecord, AttendanceSummary


@receiver(post_save, sender=AttendanceRecord)
def update_attendance_summary(sender, instance, created, **kwargs):
    """
    Update or create attendance summary when attendance is recorded
    """
    # Get or create summary for this student, year, and term
    summary, created = AttendanceSummary.objects.get_or_create(
        student=instance.student,
        academic_year=instance.academic_year,
        term=instance.term
    )
    
    # Recalculate statistics
    summary.calculate()