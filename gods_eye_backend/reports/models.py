from django.db import models
from gods_eye_backend.core.mixins import TimestampMixin


class Report(TimestampMixin):
    """
    Saved report model for tracking generated reports
    """
    
    REPORT_TYPE_CHOICES = [
        ('attendance', 'Attendance Report'),
        ('payment', 'Payment Report'),
        ('student', 'Student Report'),
        ('academic', 'Academic Report'),
        ('comprehensive', 'Comprehensive Report'),
    ]
    
    REPORT_FORMAT_CHOICES = [
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
        ('json', 'JSON'),
    ]
    
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='reports'
    )
    generated_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_reports'
    )
    
    # Report details
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Date range
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Format & file
    report_format = models.CharField(max_length=10, choices=REPORT_FORMAT_CHOICES)
    file = models.FileField(upload_to='reports/', null=True, blank=True)
    
    # Filters applied (JSON)
    filters = models.JSONField(null=True, blank=True)
    
    # Metadata
    file_size = models.IntegerField(null=True, blank=True, help_text="File size in bytes")
    generation_time = models.FloatField(null=True, blank=True, help_text="Time taken to generate (seconds)")
    
    class Meta:
        verbose_name = 'Report'
        verbose_name_plural = 'Reports'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['school', 'report_type'], name='report_school_type_idx'),
            models.Index(fields=['generated_by'], name='report_generated_by_idx'),
            models.Index(fields=['created_at'], name='report_created_idx'),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.created_at.strftime('%Y-%m-%d')}"


class ScheduledReport(TimestampMixin):
    """
    Scheduled report model for automated report generation
    """
    
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
    ]
    
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='scheduled_reports'
    )
    created_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_scheduled_reports'
    )
    
    # Schedule details
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=Report.REPORT_TYPE_CHOICES)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    
    # Recipients
    recipients = models.ManyToManyField(
        'authentication.CustomUser',
        related_name='scheduled_report_recipients'
    )
    
    # Format
    report_format = models.CharField(max_length=10, choices=Report.REPORT_FORMAT_CHOICES)
    
    # Filters
    filters = models.JSONField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    last_run = models.DateTimeField(null=True, blank=True)
    next_run = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Scheduled Report'
        verbose_name_plural = 'Scheduled Reports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.get_frequency_display()}"