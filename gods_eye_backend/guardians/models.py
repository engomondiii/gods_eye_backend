from django.db import models
from django.utils import timezone
from datetime import timedelta
from gods_eye_backend.core.mixins import TimestampMixin
from gods_eye_backend.core.constants import RELATIONSHIP_CHOICES


class Guardian(TimestampMixin):
    """
    Guardian profile model - OneToOne with User
    """
    user = models.OneToOneField(
        'authentication.CustomUser',
        on_delete=models.CASCADE,
        related_name='guardian_profile',
        limit_choices_to={'is_guardian': True}
    )
    
    # Contact Information (additional to user)
    alternate_phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    
    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=200, blank=True)
    emergency_contact_phone = models.CharField(max_length=15, blank=True)
    emergency_contact_relationship = models.CharField(max_length=50, blank=True)
    
    # Verification
    is_verified = models.BooleanField(
        default=False,
        help_text="Has this guardian been verified by school admin?"
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_guardians',
        limit_choices_to={'is_school_admin': True}
    )
    
    class Meta:
        verbose_name = 'Guardian'
        verbose_name_plural = 'Guardians'
        ordering = ['user__first_name', 'user__last_name']
    
    def __str__(self):
        return f"{self.user.get_full_name()}"
    
    @property
    def full_name(self):
        return self.user.get_full_name()


class GuardianLinkRequest(TimestampMixin):
    """
    Request to link a guardian to a student
    Requires approval from all existing guardians + teacher
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('expired', 'Expired'),
    ]
    
    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='link_requests'
    )
    guardian = models.ForeignKey(
        Guardian,
        on_delete=models.CASCADE,
        related_name='link_requests'
    )
    relationship = models.CharField(
        max_length=50,
        choices=RELATIONSHIP_CHOICES
    )
    
    # Approval System
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    requires_teacher_approval = models.BooleanField(
        default=False,
        help_text="Does this request require teacher approval?"
    )
    teacher_approved = models.BooleanField(default=False)
    teacher_approved_by = models.ForeignKey(
        'teachers.Teacher',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_link_requests'
    )
    teacher_approved_at = models.DateTimeField(null=True, blank=True)
    
    # Expiry (24 hours)
    expires_at = models.DateTimeField()
    
    # Notes
    notes = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Guardian Link Request'
        verbose_name_plural = 'Guardian Link Requests'
        ordering = ['-created_at']
        unique_together = ['student', 'guardian', 'status']
    
    def __str__(self):
        return f"{self.guardian.full_name} → {self.student.full_name} ({self.status})"
    
    def save(self, *args, **kwargs):
        """Set expiry on creation"""
        if not self.pk and not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=24)
        super().save(*args, **kwargs)
    
    @property
    def is_expired(self):
        """Check if request has expired"""
        return timezone.now() > self.expires_at and self.status == 'pending'
    
    @property
    def hours_until_expiry(self):
        """Get hours until expiry"""
        if self.status != 'pending':
            return 0
        delta = self.expires_at - timezone.now()
        return max(0, delta.total_seconds() / 3600)
    
    def get_approval_progress(self):
        """Get approval progress"""
        # Count existing guardians
        existing_guardian_count = self.student.guardian_links.count()
        
        # Count approvals
        approved_count = self.approvals.filter(approved=True).count()
        total_required = existing_guardian_count
        
        # Add teacher approval if required
        if self.requires_teacher_approval:
            total_required += 1
            if self.teacher_approved:
                approved_count += 1
        
        return {
            'approved': approved_count,
            'required': total_required,
            'pending': total_required - approved_count,
            'percentage': (approved_count / total_required * 100) if total_required > 0 else 0,
            'is_complete': approved_count >= total_required
        }


class GuardianApproval(TimestampMixin):
    """
    Individual guardian approval for a link request
    """
    link_request = models.ForeignKey(
        GuardianLinkRequest,
        on_delete=models.CASCADE,
        related_name='approvals'
    )
    guardian = models.ForeignKey(
        Guardian,
        on_delete=models.CASCADE,
        related_name='given_approvals'
    )
    approved = models.BooleanField(
        default=False,
        help_text="Has this guardian approved the request?"
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Guardian Approval'
        verbose_name_plural = 'Guardian Approvals'
        unique_together = ['link_request', 'guardian']
        ordering = ['-created_at']
    
    def __str__(self):
        status = "Approved" if self.approved else "Pending"
        return f"{self.guardian.full_name} - {status}"