from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.schools.models import School, SchoolSettings


class SchoolSettingsInline(admin.StackedInline):
    model = SchoolSettings
    can_delete = False
    verbose_name_plural = 'School Settings'


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'nemis_code', 'county', 'approval_status_badge',
        'is_active', 'created_at'
    ]
    list_filter = ['approval_status', 'is_active', 'county', 'created_at']
    search_fields = ['name', 'nemis_code', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at', 'approved_by', 'approved_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'nemis_code', 'phone', 'email', 'address')
        }),
        ('Location', {
            'fields': ('county',)
        }),
        ('Approval', {
            'fields': ('approval_status', 'approved_by', 'approved_at', 'rejection_reason')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [SchoolSettingsInline]
    
    actions = ['approve_schools', 'reject_schools', 'activate_schools', 'deactivate_schools']
    
    def approval_status_badge(self, obj):
        """Display approval status with color badge"""
        colors = {
            'pending': '#FFA500',
            'approved': '#28A745',
            'rejected': '#DC3545',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.approval_status, '#6C757D'),
            obj.get_approval_status_display()
        )
    approval_status_badge.short_description = 'Approval Status'
    
    def approve_schools(self, request, queryset):
        """Bulk approve schools"""
        from django.utils import timezone
        updated = queryset.filter(approval_status='pending').update(
            approval_status='approved',
            approved_by=request.user,
            approved_at=timezone.now()
        )
        self.message_user(request, f'{updated} school(s) approved successfully.')
    approve_schools.short_description = 'Approve selected schools'
    
    def reject_schools(self, request, queryset):
        """Bulk reject schools"""
        updated = queryset.filter(approval_status='pending').update(
            approval_status='rejected',
            rejection_reason='Rejected by admin'
        )
        self.message_user(request, f'{updated} school(s) rejected.')
    reject_schools.short_description = 'Reject selected schools'
    
    def activate_schools(self, request, queryset):
        """Bulk activate schools"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} school(s) activated.')
    activate_schools.short_description = 'Activate selected schools'
    
    def deactivate_schools(self, request, queryset):
        """Bulk deactivate schools"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} school(s) deactivated.')
    deactivate_schools.short_description = 'Deactivate selected schools'


@admin.register(SchoolSettings)
class SchoolSettingsAdmin(admin.ModelAdmin):
    list_display = [
        'school', 'current_term', 'academic_year', 'enable_biometric',
        'enable_qr_code', 'enable_sms'
    ]
    list_filter = ['current_term', 'enable_biometric', 'enable_qr_code', 'enable_sms']
    search_fields = ['school__name', 'school__nemis_code']
    
    fieldsets = (
        ('School', {
            'fields': ('school',)
        }),
        ('Attendance Settings', {
            'fields': (
                'enable_biometric', 'enable_qr_code', 'enable_otc',
                'auto_mark_absent', 'attendance_grace_period', 'school_start_time'
            )
        }),
        ('Payment Settings', {
            'fields': (
                'require_payment_approval', 'auto_send_reminders', 'reminder_days_before'
            )
        }),
        ('Notification Settings', {
            'fields': (
                'enable_sms', 'enable_email', 'enable_push_notifications'
            )
        }),
        ('Academic Settings', {
            'fields': ('current_term', 'academic_year')
        }),
    )
    
    readonly_fields = ['school']