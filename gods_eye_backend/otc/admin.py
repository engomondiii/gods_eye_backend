from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.otc.models import OneTimeCode


@admin.register(OneTimeCode)
class OneTimeCodeAdmin(admin.ModelAdmin):
    list_display = [
        'code', 'student', 'guardian', 'status_badge',
        'minutes_until_expiry', 'created_at'
    ]
    list_filter = ['is_active', 'is_used', 'created_at']
    search_fields = ['code', 'student__first_name', 'student__last_name']
    readonly_fields = ['code', 'expires_at', 'is_used', 'used_at', 'used_by', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Code Details', {
            'fields': ('code', 'student', 'guardian')
        }),
        ('Validity', {
            'fields': ('is_active', 'expires_at')
        }),
        ('Usage', {
            'fields': ('is_used', 'used_at', 'used_by')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_badge(self, obj):
        """Display status with badge"""
        if obj.is_used:
            return format_html(
                '<span style="background-color: #6C757D; color: white; padding: 3px 10px; border-radius: 3px;">USED</span>'
            )
        elif obj.is_expired:
            return format_html(
                '<span style="background-color: #DC3545; color: white; padding: 3px 10px; border-radius: 3px;">EXPIRED</span>'
            )
        elif obj.is_valid:
            return format_html(
                '<span style="background-color: #28A745; color: white; padding: 3px 10px; border-radius: 3px;">ACTIVE</span>'
            )
        else:
            return format_html(
                '<span style="background-color: #FFA500; color: white; padding: 3px 10px; border-radius: 3px;">INACTIVE</span>'
            )
    status_badge.short_description = 'Status'
    
    def minutes_until_expiry(self, obj):
        """Display minutes until expiry"""
        if obj.is_used:
            return '-'
        elif obj.is_expired:
            return format_html('<span style="color: #DC3545;">Expired</span>')
        else:
            mins = obj.minutes_until_expiry
            return format_html(
                '<span style="color: #FFA500; font-weight: bold;">{} min</span>',
                mins
            )
    minutes_until_expiry.short_description = 'Expires In'