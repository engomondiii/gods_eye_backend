from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.attendance.models import AttendanceRecord, AttendanceSummary


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'date', 'status_badge', 'check_in_time', 
        'method_badge', 'late_badge', 'marked_by', 'school'
    ]
    list_filter = [
        'status', 'check_in_method', 'is_late', 'date', 
        'school', 'academic_year', 'term'
    ]
    search_fields = [
        'student__first_name', 'student__last_name', 
        'student__admission_number'
    ]
    readonly_fields = ['duration_in_school', 'created_at', 'updated_at']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Student & School', {
            'fields': ('student', 'school', 'date')
        }),
        ('Attendance Details', {
            'fields': (
                'status', 'check_in_time', 'check_out_time', 
                'check_in_method', 'duration_in_school'
            )
        }),
        ('Late Tracking', {
            'fields': ('is_late', 'minutes_late')
        }),
        ('Manual Entry', {
            'fields': ('marked_by', 'notes')
        }),
        ('Academic Period', {
            'fields': ('academic_year', 'term')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_present', 'mark_as_absent']
    
    def status_badge(self, obj):
        """Display status with color badge"""
        colors = {
            'present': '#28A745',
            'absent': '#DC3545',
            'late': '#FFA500',
            'excused': '#17A2B8',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            colors.get(obj.status, '#6C757D'),
            obj.get_status_display().upper()
        )
    status_badge.short_description = 'Status'
    
    def method_badge(self, obj):
        """Display check-in method with badge"""
        if not obj.check_in_method:
            return '-'
        
        colors = {
            'qr_code': '#007BFF',
            'fingerprint': '#6F42C1',
            'face_recognition': '#FD7E14',
            'otc': '#20C997',
            'manual': '#6C757D',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-size: 11px;">{}</span>',
            colors.get(obj.check_in_method, '#6C757D'),
            obj.get_check_in_method_display()
        )
    method_badge.short_description = 'Method'
    
    def late_badge(self, obj):
        """Display late status"""
        if obj.is_late:
            return format_html(
                '<span style="color: #DC3545; font-weight: bold;">⏰ {} min</span>',
                obj.minutes_late
            )
        return format_html('<span style="color: #28A745;">✓ On Time</span>')
    late_badge.short_description = 'Late Status'
    
    def mark_as_present(self, request, queryset):
        """Bulk action to mark as present"""
        from django.utils import timezone
        updated = queryset.update(
            status='present',
            check_in_time=timezone.now(),
            marked_by=request.user
        )
        self.message_user(request, f'{updated} record(s) marked as present.')
    mark_as_present.short_description = 'Mark selected as present'
    
    def mark_as_absent(self, request, queryset):
        """Bulk action to mark as absent"""
        updated = queryset.update(
            status='absent',
            marked_by=request.user
        )
        self.message_user(request, f'{updated} record(s) marked as absent.')
    mark_as_absent.short_description = 'Mark selected as absent'


@admin.register(AttendanceSummary)
class AttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'academic_year', 'term', 'total_days',
        'present_days', 'absent_days', 'late_days', 
        'attendance_percentage_display'
    ]
    list_filter = ['academic_year', 'term']
    search_fields = [
        'student__first_name', 'student__last_name', 
        'student__admission_number'
    ]
    readonly_fields = [
        'total_days', 'present_days', 'absent_days', 
        'late_days', 'excused_days', 'attendance_percentage',
        'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Student & Period', {
            'fields': ('student', 'academic_year', 'term')
        }),
        ('Statistics', {
            'fields': (
                'total_days', 'present_days', 'absent_days',
                'late_days', 'excused_days', 'attendance_percentage'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['recalculate_summaries']
    
    def attendance_percentage_display(self, obj):
        """Display attendance percentage with color"""
        percentage = float(obj.attendance_percentage)
        if percentage >= 90:
            color = '#28A745'
        elif percentage >= 75:
            color = '#FFA500'
        else:
            color = '#DC3545'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{:.1f}%</span>',
            color,
            percentage
        )
    attendance_percentage_display.short_description = 'Attendance %'
    
    def recalculate_summaries(self, request, queryset):
        """Recalculate attendance summaries"""
        for summary in queryset:
            summary.calculate()
        self.message_user(request, f'{queryset.count()} summaries recalculated.')
    recalculate_summaries.short_description = 'Recalculate selected summaries'