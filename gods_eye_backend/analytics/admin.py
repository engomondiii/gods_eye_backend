from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.analytics.models import (
    DailyAnalytics,
    WeeklyAnalytics,
    MonthlyAnalytics,
    AnalyticsCache
)


@admin.register(DailyAnalytics)
class DailyAnalyticsAdmin(admin.ModelAdmin):
    list_display = [
        'school', 'date', 'total_students', 'attendance_rate_badge',
        'present_count', 'absent_count', 'total_collected_display'
    ]
    list_filter = ['school', 'date']
    search_fields = ['school__name']
    date_hierarchy = 'date'
    readonly_fields = [
        'total_students', 'active_students', 'new_students',
        'attendance_records', 'present_count', 'absent_count',
        'late_count', 'attendance_rate', 'payment_requests_created',
        'payments_received', 'total_collected', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('School & Date', {
            'fields': ('school', 'date')
        }),
        ('Student Metrics', {
            'fields': ('total_students', 'active_students', 'new_students')
        }),
        ('Attendance Metrics', {
            'fields': (
                'attendance_records', 'present_count', 'absent_count',
                'late_count', 'attendance_rate'
            )
        }),
        ('Payment Metrics', {
            'fields': (
                'payment_requests_created', 'payments_received',
                'total_collected'
            )
        }),
        ('Staff Metrics', {
            'fields': (
                'total_guardians', 'active_guardians',
                'total_teachers', 'active_teachers'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def attendance_rate_badge(self, obj):
        """Display attendance rate with color"""
        rate = obj.attendance_rate
        if rate >= 90:
            color = '#28A745'
        elif rate >= 75:
            color = '#FFA500'
        else:
            color = '#DC3545'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{:.1f}%</span>',
            color, rate
        )
    attendance_rate_badge.short_description = 'Attendance Rate'
    
    def total_collected_display(self, obj):
        """Display total collected"""
        return format_html(
            '<span style="color: #28A745; font-weight: bold;">KES {:,.2f}</span>',
            obj.total_collected
        )
    total_collected_display.short_description = 'Collected'


@admin.register(WeeklyAnalytics)
class WeeklyAnalyticsAdmin(admin.ModelAdmin):
    list_display = [
        'school', 'year', 'week_number', 'week_period',
        'avg_attendance_rate_badge', 'total_collected_display'
    ]
    list_filter = ['school', 'year', 'week_number']
    search_fields = ['school__name']
    readonly_fields = [
        'week_start', 'week_end', 'year', 'week_number',
        'avg_attendance_rate', 'total_present', 'total_absent',
        'total_late', 'total_collected', 'payment_requests_count',
        'payments_count', 'collection_rate', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('School & Period', {
            'fields': ('school', 'year', 'week_number', 'week_start', 'week_end')
        }),
        ('Attendance Metrics', {
            'fields': (
                'avg_attendance_rate', 'total_present',
                'total_absent', 'total_late'
            )
        }),
        ('Payment Metrics', {
            'fields': (
                'total_collected', 'payment_requests_count',
                'payments_count', 'collection_rate'
            )
        }),
        ('Engagement Metrics', {
            'fields': ('qr_scans', 'biometric_scans', 'otc_used', 'manual_entries')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def week_period(self, obj):
        """Display week period"""
        return f"{obj.week_start} to {obj.week_end}"
    week_period.short_description = 'Period'
    
    def avg_attendance_rate_badge(self, obj):
        """Display average attendance rate"""
        rate = obj.avg_attendance_rate
        if rate >= 90:
            color = '#28A745'
        elif rate >= 75:
            color = '#FFA500'
        else:
            color = '#DC3545'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{:.1f}%</span>',
            color, rate
        )
    avg_attendance_rate_badge.short_description = 'Avg Attendance'
    
    def total_collected_display(self, obj):
        """Display total collected"""
        return format_html(
            '<span style="color: #28A745; font-weight: bold;">KES {:,.2f}</span>',
            obj.total_collected
        )
    total_collected_display.short_description = 'Collected'


@admin.register(MonthlyAnalytics)
class MonthlyAnalyticsAdmin(admin.ModelAdmin):
    list_display = [
        'school', 'month_year', 'total_students',
        'avg_attendance_rate_badge', 'collection_rate_badge',
        'total_collected_display'
    ]
    list_filter = ['school', 'year', 'month']
    search_fields = ['school__name']
    readonly_fields = [
        'year', 'month', 'month_name', 'total_students',
        'new_students', 'students_with_guardians', 'avg_attendance_rate',
        'total_school_days', 'total_present', 'total_absent',
        'total_late', 'total_expected', 'total_collected',
        'total_outstanding', 'collection_rate', 'notifications_sent',
        'emails_sent', 'sms_sent', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('School & Period', {
            'fields': ('school', 'year', 'month', 'month_name')
        }),
        ('Student Metrics', {
            'fields': ('total_students', 'new_students', 'students_with_guardians')
        }),
        ('Attendance Metrics', {
            'fields': (
                'avg_attendance_rate', 'total_school_days',
                'total_present', 'total_absent', 'total_late'
            )
        }),
        ('Payment Metrics', {
            'fields': (
                'total_expected', 'total_collected',
                'total_outstanding', 'collection_rate'
            )
        }),
        ('Notification Metrics', {
            'fields': ('notifications_sent', 'emails_sent', 'sms_sent')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def month_year(self, obj):
        """Display month and year"""
        return f"{obj.month_name} {obj.year}"
    month_year.short_description = 'Period'
    
    def avg_attendance_rate_badge(self, obj):
        """Display average attendance rate"""
        rate = obj.avg_attendance_rate
        if rate >= 90:
            color = '#28A745'
        elif rate >= 75:
            color = '#FFA500'
        else:
            color = '#DC3545'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{:.1f}%</span>',
            color, rate
        )
    avg_attendance_rate_badge.short_description = 'Avg Attendance'
    
    def collection_rate_badge(self, obj):
        """Display collection rate"""
        rate = obj.collection_rate
        if rate >= 90:
            color = '#28A745'
        elif rate >= 70:
            color = '#FFA500'
        else:
            color = '#DC3545'
        
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{:.1f}%</span>',
            color, rate
        )
    collection_rate_badge.short_description = 'Collection Rate'
    
    def total_collected_display(self, obj):
        """Display total collected"""
        return format_html(
            '<span style="color: #28A745; font-weight: bold;">KES {:,.2f}</span>',
            obj.total_collected
        )
    total_collected_display.short_description = 'Collected'


@admin.register(AnalyticsCache)
class AnalyticsCacheAdmin(admin.ModelAdmin):
    list_display = ['cache_key', 'expires_at', 'is_expired_badge', 'created_at']
    list_filter = ['created_at', 'expires_at']
    search_fields = ['cache_key']
    readonly_fields = ['created_at', 'updated_at']
    
    def is_expired_badge(self, obj):
        """Display expiration status"""
        if obj.is_expired:
            return format_html('<span style="color: #DC3545;">✗ Expired</span>')
        return format_html('<span style="color: #28A745;">✓ Valid</span>')
    is_expired_badge.short_description = 'Status'