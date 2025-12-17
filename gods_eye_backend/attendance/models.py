from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from gods_eye_backend.core.mixins import TimestampMixin
from gods_eye_backend.core.constants import ATTENDANCE_STATUS_CHOICES


class AttendanceRecord(TimestampMixin):
    """
    Core attendance record model
    
    Supports 5 check-in methods:
    - QR Code
    - Fingerprint
    - Face Recognition
    - OTC (One-Time Code)
    - Manual Entry
    """
    
    CHECK_IN_METHOD_CHOICES = [
        ('qr_code', 'QR Code'),
        ('fingerprint', 'Fingerprint'),
        ('face_recognition', 'Face Recognition'),
        ('otc', 'One-Time Code'),
        ('manual', 'Manual Entry'),
    ]
    
    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    date = models.DateField(
        help_text="Attendance date"
    )
    check_in_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Time student checked in"
    )
    check_out_time = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Time student checked out"
    )
    status = models.CharField(
        max_length=20,
        choices=ATTENDANCE_STATUS_CHOICES,
        default='absent'
    )
    check_in_method = models.CharField(
        max_length=20,
        choices=CHECK_IN_METHOD_CHOICES,
        null=True,
        blank=True,
        help_text="Method used for check-in"
    )
    
    # Late tracking
    is_late = models.BooleanField(
        default=False,
        help_text="Was student late?"
    )
    minutes_late = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="How many minutes late"
    )
    
    # Who marked attendance
    marked_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='marked_attendances',
        help_text="Teacher who manually marked attendance"
    )
    
    # Notes
    notes = models.TextField(
        blank=True,
        help_text="Additional notes (e.g., reason for absence)"
    )
    
    # Academic period
    academic_year = models.CharField(max_length=9, default='2025')
    term = models.CharField(max_length=10, default='term_1')
    
    class Meta:
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        ordering = ['-date', '-check_in_time']
        unique_together = ['student', 'date']
        indexes = [
            models.Index(fields=['student', 'date'], name='attendance_student_date_idx'),
            models.Index(fields=['school', 'date'], name='attendance_school_date_idx'),
            models.Index(fields=['date', 'status'], name='attendance_date_status_idx'),
            models.Index(fields=['check_in_method'], name='attendance_method_idx'),
        ]
    
    def __str__(self):
        return f"{self.student.full_name} - {self.date} ({self.status})"
    
    def mark_present(self, check_in_time=None, method='manual', marked_by=None):
        """Mark student as present"""
        if check_in_time is None:
            check_in_time = timezone.now()
        
        self.check_in_time = check_in_time
        self.status = 'present'
        self.check_in_method = method
        self.marked_by = marked_by
        
        # Calculate if late
        school_settings = self.school.settings
        school_start = timezone.datetime.combine(
            self.date,
            school_settings.school_start_time
        )
        school_start = timezone.make_aware(school_start)
        
        if check_in_time > school_start:
            grace_period = timezone.timedelta(minutes=school_settings.attendance_grace_period)
            if check_in_time > school_start + grace_period:
                self.is_late = True
                self.minutes_late = int((check_in_time - school_start).total_seconds() / 60)
        
        self.save()
    
    def mark_absent(self, reason='', marked_by=None):
        """Mark student as absent"""
        self.status = 'absent'
        self.notes = reason
        self.marked_by = marked_by
        self.save()
    
    def mark_late(self, check_in_time=None, method='manual', marked_by=None):
        """Mark student as late"""
        if check_in_time is None:
            check_in_time = timezone.now()
        
        self.check_in_time = check_in_time
        self.status = 'late'
        self.is_late = True
        self.check_in_method = method
        self.marked_by = marked_by
        
        # Calculate minutes late
        school_settings = self.school.settings
        school_start = timezone.datetime.combine(
            self.date,
            school_settings.school_start_time
        )
        school_start = timezone.make_aware(school_start)
        self.minutes_late = int((check_in_time - school_start).total_seconds() / 60)
        
        self.save()
    
    @property
    def duration_in_school(self):
        """Calculate time spent in school"""
        if self.check_in_time and self.check_out_time:
            delta = self.check_out_time - self.check_in_time
            return int(delta.total_seconds() / 60)  # Return minutes
        return 0


class AttendanceSummary(TimestampMixin):
    """
    Pre-calculated attendance summary for students
    Updated nightly via Celery task
    """
    
    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='attendance_summaries'
    )
    academic_year = models.CharField(max_length=9)
    term = models.CharField(max_length=10)
    
    total_days = models.IntegerField(default=0)
    present_days = models.IntegerField(default=0)
    absent_days = models.IntegerField(default=0)
    late_days = models.IntegerField(default=0)
    excused_days = models.IntegerField(default=0)
    
    attendance_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00,
        help_text="Percentage of days present"
    )
    
    class Meta:
        verbose_name = 'Attendance Summary'
        verbose_name_plural = 'Attendance Summaries'
        unique_together = ['student', 'academic_year', 'term']
        ordering = ['-academic_year', '-term']
    
    def __str__(self):
        return f"{self.student.full_name} - {self.academic_year} {self.term}"
    
    def calculate(self):
        """Recalculate summary statistics"""
        records = AttendanceRecord.objects.filter(
            student=self.student,
            academic_year=self.academic_year,
            term=self.term
        )
        
        self.total_days = records.count()
        self.present_days = records.filter(status='present').count()
        self.absent_days = records.filter(status='absent').count()
        self.late_days = records.filter(status='late').count()
        self.excused_days = records.filter(status='excused').count()
        
        if self.total_days > 0:
            self.attendance_percentage = (self.present_days / self.total_days) * 100
        else:
            self.attendance_percentage = 0.00
        
        self.save()