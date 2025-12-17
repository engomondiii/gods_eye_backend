from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.biometrics.models import BiometricRecord, BiometricScanLog


@admin.register(BiometricRecord)
class BiometricRecordAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'biometric_type_badge', 'active_badge',
        'use_count', 'last_used', 'enrolled_at'
    ]
    list_filter = ['biometric_type', 'is_active', 'enrolled_at']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']
    readonly_fields = ['enrolled_at', 'last_used', 'use_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Student', {
            'fields': ('student', 'biometric_type', 'is_active')
        }),
        ('Fingerprint Data', {
            'fields': ('fingerprint_template', 'fingerprint_hash'),
            'classes': ('collapse',)
        }),
        ('Face Recognition Data', {
            'fields': ('face_encoding', 'face_image'),
            'classes': ('collapse',)
        }),
        ('Enrollment', {
            'fields': ('enrolled_by', 'enrolled_at')
        }),
        ('Usage', {
            'fields': ('last_used', 'use_count')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def biometric_type_badge(self, obj):
        """Display biometric type with badge"""
        colors = {
            'fingerprint': '#6F42C1',
            'face': '#FD7E14',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.biometric_type, '#6C757D'),
            obj.get_biometric_type_display()
        )
    biometric_type_badge.short_description = 'Type'
    
    def active_badge(self, obj):
        """Display active status"""
        if obj.is_active:
            return format_html('<span style="color: #28A745; font-weight: bold;">✓ Active</span>')
        return format_html('<span style="color: #DC3545;">✗ Inactive</span>')
    active_badge.short_description = 'Status'


@admin.register(BiometricScanLog)
class BiometricScanLogAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'biometric_type', 'scanned_at',
        'confidence_score', 'success_badge', 'location'
    ]
    list_filter = ['biometric_type', 'success', 'scanned_at']
    search_fields = ['student__first_name', 'student__last_name']
    readonly_fields = ['scanned_at', 'created_at', 'updated_at']
    date_hierarchy = 'scanned_at'
    
    def success_badge(self, obj):
        """Display success status"""
        if obj.success:
            return format_html(
                '<span style="color: #28A745; font-weight: bold;">✓ Success ({:.1f}%)</span>',
                obj.confidence_score
            )
        return format_html('<span style="color: #DC3545; font-weight: bold;">✗ Failed</span>')
    success_badge.short_description = 'Result'