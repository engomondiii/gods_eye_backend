from django.db import models
from gods_eye_backend.core.mixins import TimestampMixin
from gods_eye_backend.core.validators import validate_nemis_code


class School(TimestampMixin):
    """School model"""
    
    APPROVAL_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    # Basic Information
    name = models.CharField(max_length=255)
    nemis_code = models.CharField(
        max_length=9,
        unique=True,
        validators=[validate_nemis_code],
        help_text="9-digit NEMIS code"
    )
    
    # Contact Information
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    
    # Location
    county = models.ForeignKey(
        'locations.County',
        on_delete=models.PROTECT,
        related_name='schools'
    )
    
    # Approval System
    approval_status = models.CharField(
        max_length=20,
        choices=APPROVAL_STATUS_CHOICES,
        default='pending'
    )
    approved_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_schools',
        help_text="Super Admin who approved this school"
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'School'
        verbose_name_plural = 'Schools'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.nemis_code})"


class SchoolSettings(TimestampMixin):
    """School-specific settings"""
    
    school = models.OneToOneField(
        School,
        on_delete=models.CASCADE,
        related_name='settings',
        primary_key=True
    )
    
    # Attendance Settings
    enable_biometric = models.BooleanField(default=True)
    enable_qr_code = models.BooleanField(default=True)
    enable_otc = models.BooleanField(default=True)
    auto_mark_absent = models.BooleanField(default=True)
    attendance_grace_period = models.IntegerField(
        default=15,
        help_text="Grace period in minutes for late arrivals"
    )
    school_start_time = models.TimeField(
        default='08:00:00',
        help_text="School start time (for late calculation)"
    )
    
    # Payment Settings
    require_payment_approval = models.BooleanField(default=True)
    auto_send_reminders = models.BooleanField(default=True)
    reminder_days_before = models.IntegerField(
        default=7,
        help_text="Days before due date to send payment reminder"
    )
    
    # Notification Settings
    enable_sms = models.BooleanField(
        default=False,
        help_text="Enable SMS notifications (requires credits)"
    )
    enable_email = models.BooleanField(default=True)
    enable_push_notifications = models.BooleanField(default=True)
    
    # Academic Settings
    current_term = models.CharField(
        max_length=10,
        choices=[
            ('term_1', 'Term 1'),
            ('term_2', 'Term 2'),
            ('term_3', 'Term 3'),
        ],
        default='term_1'
    )
    academic_year = models.CharField(
        max_length=9,
        default='2025',
        help_text="Academic year (e.g., 2025)"
    )
    
    class Meta:
        verbose_name = 'School Settings'
        verbose_name_plural = 'School Settings'
    
    def __str__(self):
        return f"Settings for {self.school.name}"