from django.db import models
from django.utils import timezone
from gods_eye_backend.core.mixins import TimestampMixin


class BiometricRecord(TimestampMixin):
    """
    Biometric data storage for students
    Supports fingerprint and face recognition
    """
    
    BIOMETRIC_TYPE_CHOICES = [
        ('fingerprint', 'Fingerprint'),
        ('face', 'Face Recognition'),
    ]
    
    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='biometric_records'
    )
    biometric_type = models.CharField(
        max_length=20,
        choices=BIOMETRIC_TYPE_CHOICES
    )
    
    # For fingerprint
    fingerprint_template = models.TextField(
        blank=True,
        help_text="Encrypted fingerprint template data"
    )
    fingerprint_hash = models.CharField(
        max_length=255,
        blank=True,
        unique=True,
        null=True,
        help_text="Unique hash of fingerprint"
    )
    
    # For face recognition
    face_encoding = models.TextField(
        blank=True,
        help_text="Face encoding vector (base64 encoded)"
    )
    face_image = models.ImageField(
        upload_to='biometrics/faces/',
        null=True,
        blank=True,
        help_text="Reference face image"
    )
    
    # Metadata
    is_active = models.BooleanField(default=True)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    enrolled_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enrolled_biometrics'
    )
    last_used = models.DateTimeField(null=True, blank=True)
    use_count = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Biometric Record'
        verbose_name_plural = 'Biometric Records'
        ordering = ['-enrolled_at']
        indexes = [
            models.Index(fields=['student', 'biometric_type', 'is_active'], name='biometric_student_type_idx'),
            models.Index(fields=['fingerprint_hash'], name='biometric_fingerprint_idx'),
        ]
    
    def __str__(self):
        return f"{self.student.full_name} - {self.get_biometric_type_display()}"
    
    def mark_used(self):
        """Record biometric usage"""
        self.last_used = timezone.now()
        self.use_count += 1
        self.save()
        
        # Mark attendance
        from gods_eye_backend.attendance.models import AttendanceRecord
        from datetime import date
        
        method = 'fingerprint' if self.biometric_type == 'fingerprint' else 'face_recognition'
        
        record, created = AttendanceRecord.objects.get_or_create(
            student=self.student,
            date=date.today(),
            defaults={
                'school': self.student.school,
                'check_in_method': method,
                'academic_year': self.student.school.settings.academic_year,
                'term': self.student.school.settings.current_term
            }
        )
        
        if created or record.status != 'present':
            record.mark_present(
                check_in_time=timezone.now(),
                method=method
            )
        
        return record


class BiometricScanLog(TimestampMixin):
    """Log of biometric scans"""
    
    biometric_record = models.ForeignKey(
        BiometricRecord,
        on_delete=models.CASCADE,
        related_name='scan_logs',
        null=True,
        blank=True
    )
    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='biometric_scan_logs',
        null=True,
        blank=True
    )
    biometric_type = models.CharField(max_length=20)
    scanned_at = models.DateTimeField(auto_now_add=True)
    scanned_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    # Scan details
    confidence_score = models.FloatField(
        default=0.0,
        help_text="Confidence score of biometric match (0-100)"
    )
    device_info = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=200, blank=True)
    
    # Result
    success = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Biometric Scan Log'
        verbose_name_plural = 'Biometric Scan Logs'
        ordering = ['-scanned_at']
    
    def __str__(self):
        student_name = self.student.full_name if self.student else 'Unknown'
        return f"{student_name} - {self.biometric_type} - {self.scanned_at}"