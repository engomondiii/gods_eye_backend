from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.qrcodes.models import QRCode, QRCodeScanLog


@admin.register(QRCode)
class QRCodeAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'code', 'active_badge', 'scan_count', 
        'last_scanned', 'generated_at'
    ]
    list_filter = ['is_active', 'generated_at']
    search_fields = ['student__first_name', 'student__last_name', 'code']
    readonly_fields = ['generated_at', 'last_scanned', 'scan_count', 'created_at', 'updated_at']
    
    fieldsets = (
        ('QR Code Details', {
            'fields': ('student', 'code', 'is_active')
        }),
        ('Usage Statistics', {
            'fields': ('scan_count', 'last_scanned', 'generated_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_qrcodes', 'deactivate_qrcodes']
    
    def active_badge(self, obj):
        """Display active status with badge"""
        if obj.is_active:
            return format_html(
                '<span style="background-color: #28A745; color: white; padding: 3px 10px; border-radius: 3px;">ACTIVE</span>'
            )
        return format_html(
            '<span style="background-color: #DC3545; color: white; padding: 3px 10px; border-radius: 3px;">INACTIVE</span>'
        )
    active_badge.short_description = 'Status'
    
    def activate_qrcodes(self, request, queryset):
        """Bulk activate QR codes"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} QR code(s) activated.')
    activate_qrcodes.short_description = 'Activate selected QR codes'
    
    def deactivate_qrcodes(self, request, queryset):
        """Bulk deactivate QR codes"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} QR code(s) deactivated.')
    deactivate_qrcodes.short_description = 'Deactivate selected QR codes'


@admin.register(QRCodeScanLog)
class QRCodeScanLogAdmin(admin.ModelAdmin):
    list_display = [
        'qr_code', 'scanned_at', 'scanned_by', 
        'location', 'success_badge'
    ]
    list_filter = ['success', 'scanned_at']
    search_fields = [
        'qr_code__student__first_name', 'qr_code__student__last_name',
        'qr_code__code', 'location'
    ]
    readonly_fields = ['scanned_at', 'created_at', 'updated_at']
    date_hierarchy = 'scanned_at'
    
    def success_badge(self, obj):
        """Display success status"""
        if obj.success:
            return format_html('<span style="color: #28A745; font-weight: bold;">✓ Success</span>')
        return format_html('<span style="color: #DC3545; font-weight: bold;">✗ Failed</span>')
    success_badge.short_description = 'Status'