from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.reports.models import Report, ScheduledReport


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'school', 'report_type_badge', 'report_format_badge',
        'date_range', 'generated_by', 'generation_time_display', 'created_at'
    ]
    list_filter = ['school', 'report_type', 'report_format', 'created_at']
    search_fields = ['title', 'description', 'school__name']
    readonly_fields = ['file_size', 'generation_time', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Report Details', {
            'fields': ('school', 'generated_by', 'report_type', 'title', 'description')
        }),
        ('Date Range', {
            'fields': ('start_date', 'end_date')
        }),
        ('Format & File', {
            'fields': ('report_format', 'file')
        }),
        ('Filters', {
            'fields': ('filters',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('file_size', 'generation_time'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def report_type_badge(self, obj):
        """Display report type with badge"""
        colors = {
            'attendance': '#007BFF',
            'payment': '#28A745',
            'student': '#FD7E14',
            'academic': '#6F42C1',
            'comprehensive': '#DC3545',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.report_type, '#6C757D'),
            obj.get_report_type_display()
        )
    report_type_badge.short_description = 'Type'
    
    def report_format_badge(self, obj):
        """Display report format"""
        colors = {
            'pdf': '#DC3545',
            'excel': '#28A745',
            'csv': '#007BFF',
            'json': '#FFA500',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            colors.get(obj.report_format, '#6C757D'),
            obj.report_format.upper()
        )
    report_format_badge.short_description = 'Format'
    
    def date_range(self, obj):
        """Display date range"""
        return f"{obj.start_date} to {obj.end_date}"
    date_range.short_description = 'Period'
    
    def generation_time_display(self, obj):
        """Display generation time"""
        if obj.generation_time:
            return format_html(
                '<span style="color: #6C757D;">{:.2f}s</span>',
                obj.generation_time
            )
        return '-'
    generation_time_display.short_description = 'Generation Time'


@admin.register(ScheduledReport)
class ScheduledReportAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'school', 'report_type_badge', 'frequency_badge',
        'active_badge', 'last_run', 'next_run'
    ]
    list_filter = ['school', 'report_type', 'frequency', 'is_active']
    search_fields = ['name', 'school__name']
    filter_horizontal = ['recipients']
    readonly_fields = ['last_run', 'next_run', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Schedule Details', {
            'fields': ('school', 'created_by', 'name', 'report_type', 'frequency')
        }),
        ('Recipients', {
            'fields': ('recipients',)
        }),
        ('Format & Filters', {
            'fields': ('report_format', 'filters')
        }),
        ('Status & Schedule', {
            'fields': ('is_active', 'last_run', 'next_run')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_schedules', 'deactivate_schedules']
    
    def report_type_badge(self, obj):
        """Display report type"""
        colors = {
            'attendance': '#007BFF',
            'payment': '#28A745',
            'student': '#FD7E14',
            'academic': '#6F42C1',
            'comprehensive': '#DC3545',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.report_type, '#6C757D'),
            obj.get_report_type_display()
        )
    report_type_badge.short_description = 'Type'
    
    def frequency_badge(self, obj):
        """Display frequency"""
        colors = {
            'daily': '#007BFF',
            'weekly': '#28A745',
            'monthly': '#FD7E14',
            'quarterly': '#6F42C1',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.frequency, '#6C757D'),
            obj.get_frequency_display()
        )
    frequency_badge.short_description = 'Frequency'
    
    def active_badge(self, obj):
        """Display active status"""
        if obj.is_active:
            return format_html('<span style="color: #28A745; font-weight: bold;">✓ Active</span>')
        return format_html('<span style="color: #DC3545;">✗ Inactive</span>')
    active_badge.short_description = 'Status'
    
    def activate_schedules(self, request, queryset):
        """Bulk activate schedules"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} schedule(s) activated.')
    activate_schedules.short_description = 'Activate selected schedules'
    
    def deactivate_schedules(self, request, queryset):
        """Bulk deactivate schedules"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} schedule(s) deactivated.')
    deactivate_schedules.short_description = 'Deactivate selected schedules'