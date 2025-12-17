from django.db import models
from gods_eye_backend.core.mixins import TimestampMixin


class DailyAnalytics(TimestampMixin):
    """
    Daily analytics snapshot for schools
    Pre-calculated daily metrics
    """
    
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='daily_analytics'
    )
    date = models.DateField()
    
    # Student metrics
    total_students = models.IntegerField(default=0)
    active_students = models.IntegerField(default=0)
    new_students = models.IntegerField(default=0)
    
    # Attendance metrics
    attendance_records = models.IntegerField(default=0)
    present_count = models.IntegerField(default=0)
    absent_count = models.IntegerField(default=0)
    late_count = models.IntegerField(default=0)
    attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Payment metrics
    payment_requests_created = models.IntegerField(default=0)
    payments_received = models.IntegerField(default=0)
    total_collected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Guardian metrics
    total_guardians = models.IntegerField(default=0)
    active_guardians = models.IntegerField(default=0)
    
    # Teacher metrics
    total_teachers = models.IntegerField(default=0)
    active_teachers = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Daily Analytics'
        verbose_name_plural = 'Daily Analytics'
        unique_together = ['school', 'date']
        ordering = ['-date']
        indexes = [
            models.Index(fields=['school', 'date'], name='analytics_school_date_idx'),
            models.Index(fields=['date'], name='analytics_date_idx'),
        ]
    
    def __str__(self):
        return f"{self.school.name} - {self.date}"


class WeeklyAnalytics(TimestampMixin):
    """
    Weekly analytics snapshot for schools
    """
    
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='weekly_analytics'
    )
    week_start = models.DateField()
    week_end = models.DateField()
    year = models.IntegerField()
    week_number = models.IntegerField()
    
    # Attendance metrics
    avg_attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_present = models.IntegerField(default=0)
    total_absent = models.IntegerField(default=0)
    total_late = models.IntegerField(default=0)
    
    # Payment metrics
    total_collected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_requests_count = models.IntegerField(default=0)
    payments_count = models.IntegerField(default=0)
    collection_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Engagement metrics
    qr_scans = models.IntegerField(default=0)
    biometric_scans = models.IntegerField(default=0)
    otc_used = models.IntegerField(default=0)
    manual_entries = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Weekly Analytics'
        verbose_name_plural = 'Weekly Analytics'
        unique_together = ['school', 'year', 'week_number']
        ordering = ['-year', '-week_number']
    
    def __str__(self):
        return f"{self.school.name} - Week {self.week_number}, {self.year}"


class MonthlyAnalytics(TimestampMixin):
    """
    Monthly analytics snapshot for schools
    """
    
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='monthly_analytics'
    )
    year = models.IntegerField()
    month = models.IntegerField()
    month_name = models.CharField(max_length=20)
    
    # Student metrics
    total_students = models.IntegerField(default=0)
    new_students = models.IntegerField(default=0)
    students_with_guardians = models.IntegerField(default=0)
    
    # Attendance metrics
    avg_attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_school_days = models.IntegerField(default=0)
    total_present = models.IntegerField(default=0)
    total_absent = models.IntegerField(default=0)
    total_late = models.IntegerField(default=0)
    
    # Payment metrics
    total_expected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_collected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_outstanding = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    collection_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Notification metrics
    notifications_sent = models.IntegerField(default=0)
    emails_sent = models.IntegerField(default=0)
    sms_sent = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = 'Monthly Analytics'
        verbose_name_plural = 'Monthly Analytics'
        unique_together = ['school', 'year', 'month']
        ordering = ['-year', '-month']
    
    def __str__(self):
        return f"{self.school.name} - {self.month_name} {self.year}"


class AnalyticsCache(TimestampMixin):
    """
    Cache for frequently accessed analytics queries
    """
    
    cache_key = models.CharField(max_length=255, unique=True)
    cache_data = models.JSONField()
    expires_at = models.DateTimeField()
    
    class Meta:
        verbose_name = 'Analytics Cache'
        verbose_name_plural = 'Analytics Caches'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.cache_key
    
    @property
    def is_expired(self):
        """Check if cache is expired"""
        from django.utils import timezone
        return timezone.now() > self.expires_at