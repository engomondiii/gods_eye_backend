from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from gods_eye_backend.core.mixins import TimestampMixin
from gods_eye_backend.core.constants import (
    EDUCATION_LEVEL_CHOICES,
    GRADE_CHOICES,
    TERM_CHOICES,
    GENDER_CHOICES,
    RELATIONSHIP_CHOICES
)
from gods_eye_backend.core.validators import (
    validate_upi_number,
    validate_birth_certificate
)
from gods_eye_backend.core.utils import calculate_age
from datetime import date


class Student(TimestampMixin):
    """
    Student model - Kenya CBC (Competency-Based Curriculum) System
    
    Supports:
    - Pre-Primary (PP1, PP2)
    - Primary (Grade 1-6)
    - Junior Secondary (Grade 7-9)
    - Senior Secondary (Form 1-4)
    """
    
    # ==========================================
    # PERSONAL INFORMATION
    # ==========================================
    first_name = models.CharField(
        max_length=100,
        help_text="Student's first name"
    )
    middle_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Student's middle name (optional)"
    )
    last_name = models.CharField(
        max_length=100,
        help_text="Student's last name"
    )
    date_of_birth = models.DateField(
        help_text="Student's date of birth"
    )
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        help_text="Student's gender"
    )
    birth_certificate_number = models.CharField(
        max_length=10,
        validators=[validate_birth_certificate],
        help_text="6-10 digit birth certificate number"
    )
    
    # ==========================================
    # SCHOOL & LOCATION INFORMATION
    # ==========================================
    county = models.ForeignKey(
        'locations.County',
        on_delete=models.PROTECT,
        related_name='students',
        help_text="County where student resides"
    )
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='students',
        help_text="School where student is enrolled"
    )
    
    # ==========================================
    # ACADEMIC INFORMATION (Kenya CBC)
    # ==========================================
    education_level = models.CharField(
        max_length=30,
        choices=EDUCATION_LEVEL_CHOICES,
        help_text="Education level (Pre-Primary, Primary, Junior/Senior Secondary)"
    )
    current_grade = models.CharField(
        max_length=20,
        choices=GRADE_CHOICES,
        help_text="Current grade/class"
    )
    stream = models.CharField(
        max_length=50,
        blank=True,
        help_text="Class stream (e.g., Red, Blue, A, B)"
    )
    admission_number = models.CharField(
        max_length=50,
        help_text="Unique admission number within the school"
    )
    upi_number = models.CharField(
        max_length=20,
        unique=True,
        validators=[validate_upi_number],
        help_text="Unique Personal Identifier - National education ID (10+ characters)"
    )
    year_of_admission = models.IntegerField(
        validators=[MinValueValidator(1990), MaxValueValidator(2030)],
        help_text="Year student was admitted to the school"
    )
    current_term = models.CharField(
        max_length=10,
        choices=TERM_CHOICES,
        default='term_1',
        help_text="Current academic term"
    )
    
    # ==========================================
    # HOUSE SYSTEM (for schools using house system)
    # ==========================================
    house_name = models.CharField(
        max_length=100,
        blank=True,
        help_text="Student's house name (e.g., Mt. Kenya, Kilimanjaro, Meru, Elgon)"
    )
    house_color = models.CharField(
        max_length=50,
        blank=True,
        help_text="House color (e.g., Blue, Red, Green, Yellow)"
    )
    
    # ==========================================
    # SPECIAL NEEDS
    # ==========================================
    has_special_needs = models.BooleanField(
        default=False,
        help_text="Does student have any special needs?"
    )
    special_needs_description = models.TextField(
        blank=True,
        help_text="Description of special needs (if applicable)"
    )
    
    # ==========================================
    # BIOMETRIC DATA (for attendance tracking)
    # ==========================================
    fingerprint_id = models.CharField(
        max_length=255,
        blank=True,
        unique=True,
        null=True,
        help_text="Unique fingerprint identifier"
    )
    qr_code = models.CharField(
        max_length=100,
        blank=True,
        unique=True,
        null=True,
        help_text="Unique QR code for attendance (Format: GE-{studentId}-{timestamp})"
    )
    face_data = models.TextField(
        blank=True,
        help_text="Encrypted base64 face recognition data"
    )
    
    # ==========================================
    # PROFILE
    # ==========================================
    photo = models.ImageField(
        upload_to='students/',
        null=True,
        blank=True,
        help_text="Student's profile photo"
    )
    
    # ==========================================
    # STATUS
    # ==========================================
    is_active = models.BooleanField(
        default=True,
        help_text="Is student currently active in the school?"
    )
    
    class Meta:
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
        ordering = ['first_name', 'last_name']
        unique_together = [
            ['school', 'admission_number'],  # Admission number unique per school
        ]
        indexes = [
            models.Index(fields=['upi_number'], name='student_upi_idx'),
            models.Index(fields=['admission_number'], name='student_admission_idx'),
            models.Index(fields=['school', 'current_grade', 'stream'], name='student_class_idx'),
            models.Index(fields=['school', 'is_active'], name='student_school_active_idx'),
            models.Index(fields=['birth_certificate_number'], name='student_birth_cert_idx'),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} - {self.admission_number}"
    
    def get_full_name(self):
        """Return full name including middle name"""
        if self.middle_name:
            return f"{self.first_name} {self.middle_name} {self.last_name}".strip()
        return f"{self.first_name} {self.last_name}".strip()
    
    @property
    def age(self):
        """Calculate student's current age"""
        return calculate_age(self.date_of_birth)
    
    @property
    def full_name(self):
        """Property to access full name"""
        return self.get_full_name()
    
    @property
    def grade_and_stream(self):
        """Return formatted grade and stream"""
        grade_display = self.get_current_grade_display()
        if self.stream:
            return f"{grade_display} {self.stream}"
        return grade_display
    
    @property
    def class_identifier(self):
        """Return class identifier (grade + stream)"""
        return f"{self.current_grade}_{self.stream}" if self.stream else self.current_grade
    
    def clean(self):
        """Validate student data"""
        super().clean()
        
        # Validate age is between 3 and 25
        age = self.age
        if age < 3:
            raise ValidationError({
                'date_of_birth': 'Student must be at least 3 years old'
            })
        if age > 25:
            raise ValidationError({
                'date_of_birth': 'Student age cannot exceed 25 years'
            })
        
        # Validate admission number is unique within school
        if self.pk:
            # Updating existing student
            existing = Student.objects.filter(
                school=self.school,
                admission_number=self.admission_number
            ).exclude(pk=self.pk)
        else:
            # Creating new student
            existing = Student.objects.filter(
                school=self.school,
                admission_number=self.admission_number
            )
        
        if existing.exists():
            raise ValidationError({
                'admission_number': f'A student with admission number {self.admission_number} already exists in {self.school.name}'
            })
    
    def save(self, *args, **kwargs):
        """Override save to perform validation"""
        self.full_clean()
        super().save(*args, **kwargs)


class GuardianStudentLink(TimestampMixin):
    """
    Many-to-many relationship between Guardians and Students
    
    Business Rules:
    - Maximum 5 guardians per student
    - One guardian must be marked as primary
    - First guardian is automatically set as primary
    - Relationship type must be specified
    """
    
    guardian = models.ForeignKey(
        'guardians.Guardian',
        on_delete=models.CASCADE,
        related_name='student_links',
        help_text="Guardian linked to this student"
    )
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='guardian_links',
        help_text="Student linked to this guardian"
    )
    relationship = models.CharField(
        max_length=50,
        choices=RELATIONSHIP_CHOICES,
        help_text="Guardian's relationship to student"
    )
    is_primary = models.BooleanField(
        default=False,
        help_text="Is this the primary guardian for this student?"
    )
    linked_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this link was created"
    )
    
    # Additional contact preferences
    can_receive_sms = models.BooleanField(
        default=True,
        help_text="Can receive SMS notifications for this student"
    )
    can_receive_email = models.BooleanField(
        default=True,
        help_text="Can receive email notifications for this student"
    )
    can_approve_payments = models.BooleanField(
        default=True,
        help_text="Can approve payment requests for this student"
    )
    can_pick_up_student = models.BooleanField(
        default=True,
        help_text="Authorized to pick up student from school"
    )
    
    class Meta:
        verbose_name = 'Guardian-Student Link'
        verbose_name_plural = 'Guardian-Student Links'
        unique_together = [
            ['guardian', 'student'],  # Each guardian-student pair is unique
        ]
        ordering = ['-is_primary', '-linked_at']
        indexes = [
            models.Index(fields=['student', 'is_primary'], name='link_student_primary_idx'),
            models.Index(fields=['guardian'], name='link_guardian_idx'),
        ]
    
    def __str__(self):
        return f"{self.guardian.user.get_full_name()} → {self.student.get_full_name()} ({self.get_relationship_display()})"
    
    def clean(self):
        """Validate guardian-student link"""
        super().clean()
        
        # Check maximum 5 guardians per student
        if not self.pk:  # Only check on creation
            existing_count = GuardianStudentLink.objects.filter(
                student=self.student
            ).count()
            
            if existing_count >= 5:
                raise ValidationError(
                    f'Student {self.student.full_name} already has the maximum of 5 guardians. '
                    f'Please remove an existing guardian before adding a new one.'
                )
        
        # If this is set as primary, ensure only one primary per student
        if self.is_primary:
            existing_primary = GuardianStudentLink.objects.filter(
                student=self.student,
                is_primary=True
            )
            
            if self.pk:
                existing_primary = existing_primary.exclude(pk=self.pk)
            
            if existing_primary.exists():
                raise ValidationError({
                    'is_primary': f'Student {self.student.full_name} already has a primary guardian. '
                                 f'Please unset the current primary guardian first.'
                })
    
    def save(self, *args, **kwargs):
        """Override save to perform validation"""
        # If this is the first guardian, automatically set as primary
        if not self.pk:  # Only on creation
            existing_count = GuardianStudentLink.objects.filter(
                student=self.student
            ).count()
            
            if existing_count == 0:
                self.is_primary = True
        
        self.full_clean()
        super().save(*args, **kwargs)