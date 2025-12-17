from django.db import models
from gods_eye_backend.core.mixins import TimestampMixin
from gods_eye_backend.core.constants import GRADE_CHOICES, TERM_CHOICES


class Teacher(TimestampMixin):
    """
    Teacher profile model - OneToOne with User
    """
    user = models.OneToOneField(
        'authentication.CustomUser',
        on_delete=models.CASCADE,
        related_name='teacher_profile',
        limit_choices_to={'is_teacher': True}
    )
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='teachers'
    )
    employee_number = models.CharField(
        max_length=50,
        help_text="Unique employee number within the school"
    )
    subject_specialization = models.CharField(
        max_length=100,
        blank=True,
        help_text="Primary subject taught"
    )
    is_active = models.BooleanField(default=True)
    hired_date = models.DateField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Teacher'
        verbose_name_plural = 'Teachers'
        ordering = ['user__first_name', 'user__last_name']
        unique_together = ['school', 'employee_number']
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.school.name}"
    
    @property
    def full_name(self):
        return self.user.get_full_name()


class ClassAssignment(TimestampMixin):
    """
    Teacher class assignment model
    """
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name='class_assignments'
    )
    grade = models.CharField(max_length=20, choices=GRADE_CHOICES)
    stream = models.CharField(
        max_length=50,
        blank=True,
        help_text="e.g., Red, Blue, A, B"
    )
    subject = models.CharField(
        max_length=100,
        help_text="Subject taught to this class"
    )
    academic_year = models.CharField(
        max_length=9,
        default='2025',
        help_text="Academic year (e.g., 2025)"
    )
    term = models.CharField(
        max_length=10,
        choices=TERM_CHOICES,
        default='term_1'
    )
    is_class_teacher = models.BooleanField(
        default=False,
        help_text="Is this teacher the class teacher for this class?"
    )
    
    class Meta:
        verbose_name = 'Class Assignment'
        verbose_name_plural = 'Class Assignments'
        ordering = ['grade', 'stream']
        unique_together = ['teacher', 'grade', 'stream', 'subject', 'academic_year', 'term']
    
    def __str__(self):
        stream_str = f" {self.stream}" if self.stream else ""
        return f"{self.teacher.user.get_full_name()} - {self.get_grade_display()}{stream_str} ({self.subject})"