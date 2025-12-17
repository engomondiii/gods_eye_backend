from django.db import models
from django.utils import timezone
from gods_eye_backend.core.mixins import TimestampMixin
from gods_eye_backend.core.constants import (
    NOTIFICATION_TYPE_CHOICES,
    NOTIFICATION_CHANNEL_CHOICES
)


class Notification(TimestampMixin):
    """
    Notification model for multi-channel notifications
    """
    
    recipient = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    
    # Content
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPE_CHOICES
    )
    
    # Channels
    send_email = models.BooleanField(default=False)
    send_sms = models.BooleanField(default=False)
    send_push = models.BooleanField(default=False)
    in_app = models.BooleanField(default=True)
    
    # Status
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Delivery status
    email_sent = models.BooleanField(default=False)
    email_sent_at = models.DateTimeField(null=True, blank=True)
    sms_sent = models.BooleanField(default=False)
    sms_sent_at = models.DateTimeField(null=True, blank=True)
    push_sent = models.BooleanField(default=False)
    push_sent_at = models.DateTimeField(null=True, blank=True)
    
    # Related objects (optional)
    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    payment_request = models.ForeignKey(
        'payments.PaymentRequest',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    attendance_record = models.ForeignKey(
        'attendance.AttendanceRecord',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    
    # Data payload (JSON for frontend)
    data = models.JSONField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read'], name='notif_recipient_read_idx'),
            models.Index(fields=['notification_type'], name='notif_type_idx'),
            models.Index(fields=['created_at'], name='notif_created_idx'),
        ]
    
    def __str__(self):
        return f"{self.recipient.get_full_name()} - {self.title}"
    
    def mark_as_read(self):
        """Mark notification as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()
    
    def mark_email_sent(self):
        """Mark email as sent"""
        self.email_sent = True
        self.email_sent_at = timezone.now()
        self.save()
    
    def mark_sms_sent(self):
        """Mark SMS as sent"""
        self.sms_sent = True
        self.sms_sent_at = timezone.now()
        self.save()
    
    def mark_push_sent(self):
        """Mark push as sent"""
        self.push_sent = True
        self.push_sent_at = timezone.now()
        self.save()


class NotificationPreference(TimestampMixin):
    """
    User notification preferences
    """
    
    user = models.OneToOneField(
        'authentication.CustomUser',
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    
    # Attendance notifications
    attendance_email = models.BooleanField(default=True)
    attendance_sms = models.BooleanField(default=True)
    attendance_push = models.BooleanField(default=True)
    
    # Payment notifications
    payment_email = models.BooleanField(default=True)
    payment_sms = models.BooleanField(default=True)
    payment_push = models.BooleanField(default=True)
    
    # General notifications
    general_email = models.BooleanField(default=True)
    general_sms = models.BooleanField(default=False)
    general_push = models.BooleanField(default=True)
    
    # Academic notifications
    academic_email = models.BooleanField(default=True)
    academic_sms = models.BooleanField(default=False)
    academic_push = models.BooleanField(default=True)
    
    # Emergency notifications (always enabled)
    emergency_email = models.BooleanField(default=True)
    emergency_sms = models.BooleanField(default=True)
    emergency_push = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Notification Preference'
        verbose_name_plural = 'Notification Preferences'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - Preferences"
    
    def get_channels_for_type(self, notification_type):
        """
        Get enabled channels for a notification type
        Returns dict with email, sms, push flags
        """
        if notification_type == 'attendance':
            return {
                'email': self.attendance_email,
                'sms': self.attendance_sms,
                'push': self.attendance_push
            }
        elif notification_type == 'payment':
            return {
                'email': self.payment_email,
                'sms': self.payment_sms,
                'push': self.payment_push
            }
        elif notification_type == 'general':
            return {
                'email': self.general_email,
                'sms': self.general_sms,
                'push': self.general_push
            }
        elif notification_type == 'academic':
            return {
                'email': self.academic_email,
                'sms': self.academic_sms,
                'push': self.academic_push
            }
        elif notification_type == 'emergency':
            return {
                'email': self.emergency_email,
                'sms': self.emergency_sms,
                'push': self.emergency_push
            }
        else:
            return {'email': False, 'sms': False, 'push': False}