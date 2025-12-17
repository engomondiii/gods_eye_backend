from django.db import models
from django.utils import timezone
from datetime import timedelta
from gods_eye_backend.core.mixins import TimestampMixin
import secrets


class QRCode(TimestampMixin):
    """
    QR Code model for attendance
    
    Format: GE-{studentId}-{timestamp}
    Example: GE-123-1704067200
    """
    
    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='qr_codes'
    )
    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique QR code string"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Is this QR code active?"
    )
    generated_at = models.DateTimeField(auto_now_add=True)
    last_scanned = models.DateTimeField(null=True, blank=True)
    scan_count = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'QR Code'
        verbose_name_plural = 'QR Codes'
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['code'], name='qrcode_code_idx'),
            models.Index(fields=['student', 'is_active'], name='qrcode_student_active_idx'),
        ]
    
    def __str__(self):
        return f"{self.student.full_name} - {self.code}"
    
    @classmethod
    def generate_code(cls, student):
        """Generate unique QR code for student"""
        timestamp = int(timezone.now().timestamp())
        code = f"GE-{student.id}-{timestamp}"
        return code
    
    def scan(self):
        """Record QR code scan"""
        self.last_scanned = timezone.now()
        self.scan_count += 1
        self.save()
        
        # Mark attendance
        from gods_eye_backend.attendance.models import AttendanceRecord
        from datetime import date
        
        record, created = AttendanceRecord.objects.get_or_create(
            student=self.student,
            date=date.today(),
            defaults={
                'school': self.student.school,
                'check_in_method': 'qr_code',
                'academic_year': self.student.school.settings.academic_year,
                'term': self.student.school.settings.current_term
            }
        )
        
        if created or record.status != 'present':
            record.mark_present(
                check_in_time=timezone.now(),
                method='qr_code'
            )
        
        return record


class QRCodeScanLog(TimestampMixin):
    """Log of QR code scans"""
    
    qr_code = models.ForeignKey(
        QRCode,
        on_delete=models.CASCADE,
        related_name='scan_logs'
    )
    scanned_at = models.DateTimeField(auto_now_add=True)
    scanned_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="User who scanned the QR code (if manual scan)"
    )
    location = models.CharField(
        max_length=200,
        blank=True,
        help_text="Location where scan occurred"
    )
    device_info = models.CharField(
        max_length=200,
        blank=True,
        help_text="Device information"
    )
    success = models.BooleanField(
        default=True,
        help_text="Was scan successful?"
    )
    error_message = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'QR Code Scan Log'
        verbose_name_plural = 'QR Code Scan Logs'
        ordering = ['-scanned_at']
    
    def __str__(self):
        return f"{self.qr_code.student.full_name} - {self.scanned_at}"