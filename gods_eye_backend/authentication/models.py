from django.contrib.auth.models import AbstractUser
from django.db import models
from gods_eye_backend.core.validators import validate_kenyan_phone


class CustomUser(AbstractUser):
    """
    Custom User Model with role-based flags
    Supports 4 roles: Super Admin, School Admin, Teacher, Guardian
    """
    
    # Extended fields
    middle_name = models.CharField(max_length=100, blank=True)
    phone = models.CharField(
        max_length=15, 
        blank=True, 
        validators=[validate_kenyan_phone],
        help_text="Format: +254XXXXXXXXX"
    )
    
    # Role flags (CRITICAL - determines access level)
    is_superadmin = models.BooleanField(
        default=False,
        help_text="Designates that this user has all permissions (Super Admin)"
    )
    is_school_admin = models.BooleanField(
        default=False,
        help_text="Designates that this user is a school administrator"
    )
    is_teacher = models.BooleanField(
        default=False,
        help_text="Designates that this user is a teacher"
    )
    is_guardian = models.BooleanField(
        default=False,
        help_text="Designates that this user is a guardian"
    )
    
    # School relationship (added after School model creation)
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        help_text="School this user belongs to (null for Super Admin and Guardians)"
    )
    
    # Profile
    profile_photo = models.ImageField(
        upload_to='profiles/',
        null=True,
        blank=True
    )
    bio = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['username']),
            models.Index(fields=['is_superadmin', 'is_school_admin', 'is_teacher', 'is_guardian']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.username})"
    
    def get_full_name(self):
        """Return full name including middle name"""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}".strip()
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_role(self):
        """
        Return user's primary role
        Priority: Super Admin > School Admin > Teacher > Guardian
        """
        if self.is_superadmin:
            return 'super_admin'
        elif self.is_school_admin:
            return 'school_admin'
        elif self.is_teacher:
            return 'teacher'
        elif self.is_guardian:
            return 'guardian'
        return 'no_role'
    
    def get_role_display(self):
        """Return user's role in display format"""
        role = self.get_role()
        role_map = {
            'super_admin': 'Super Admin',
            'school_admin': 'School Admin',
            'teacher': 'Teacher',
            'guardian': 'Guardian',
            'no_role': 'No Role Assigned'
        }
        return role_map.get(role, 'Unknown')
    
    @property
    def has_role(self):
        """Check if user has any role assigned"""
        return any([
            self.is_superadmin,
            self.is_school_admin,
            self.is_teacher,
            self.is_guardian
        ])
    
    def save(self, *args, **kwargs):
        """Override save to ensure role consistency"""
        # Super admins should not have a school
        if self.is_superadmin and self.school:
            self.school = None
        
        # Guardians typically don't have a school
        # (they're linked to students who have schools)
        if self.is_guardian and self.school:
            self.school = None
        
        super().save(*args, **kwargs)