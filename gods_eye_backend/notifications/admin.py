from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.notifications.models import Notification, NotificationPreference


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'recipient', 'notification_type_badge',
        'channels_badge', 'read_badge', 'created_at'
    ]
    list_filter = [
        'notification_type', 'is_read', 'send_email',
        'send_sms', 'send_push', 'created_at'
    ]
    search_fields = ['title', 'message', 'recipient__email', 'recipient__first_name']
    readonly_fields = [
        'email_sent', 'email_sent_at', 'sms_sent', 'sms_sent_at',
        'push_sent', 'push_sent_at', 'read_at', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Notification Details', {
            'fields': ('recipient', 'title', 'message', 'notification_type')
        }),
        ('Channels', {
            'fields': ('send_email', 'send_sms', 'send_push', 'in_app')
        }),
        ('Read Status', {
            'fields': ('is_read', 'read_at')
        }),
        ('Delivery Status', {
            'fields': (
                'email_sent', 'email_sent_at',
                'sms_sent', 'sms_sent_at',
                'push_sent', 'push_sent_at'
            )
        }),
        ('Related Objects', {
            'fields': ('student', 'payment_request', 'attendance_record', 'data'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def notification_type_badge(self, obj):
        """Display notification type with badge"""
        colors = {
            'attendance': '#007BFF',
            'payment': '#28A745',
            'general': '#6C757D',
            'emergency': '#DC3545',
            'academic': '#FD7E14',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.notification_type, '#6C757D'),
            obj.get_notification_type_display()
        )
    notification_type_badge.short_description = 'Type'
    
    def channels_badge(self, obj):
        """Display enabled channels"""
        channels = []
        if obj.send_email:
            channels.append('📧 Email')
        if obj.send_sms:
            channels.append('📱 SMS')
        if obj.send_push:
            channels.append('🔔 Push')
        if obj.in_app:
            channels.append('📬 In-App')
        
        return format_html('<br>'.join(channels))
    channels_badge.short_description = 'Channels'
    
    def read_badge(self, obj):
        """Display read status"""
        if obj.is_read:
            return format_html(
                '<span style="color: #28A745; font-weight: bold;">✓ Read</span>'
            )
        return format_html(
            '<span style="color: #FFA500; font-weight: bold;">⏳ Unread</span>'
        )
    read_badge.short_description = 'Status'
    
    def mark_as_read(self, request, queryset):
        """Bulk mark as read"""
        from django.utils import timezone
        updated = queryset.update(is_read=True, read_at=timezone.now())
        self.message_user(request, f'{updated} notification(s) marked as read.')
    mark_as_read.short_description = 'Mark selected as read'
    
    def mark_as_unread(self, request, queryset):
        """Bulk mark as unread"""
        updated = queryset.update(is_read=False, read_at=None)
        self.message_user(request, f'{updated} notification(s) marked as unread.')
    mark_as_unread.short_description = 'Mark selected as unread'


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'attendance_channels', 'payment_channels', 'general_channels']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Attendance Notifications', {
            'fields': ('attendance_email', 'attendance_sms', 'attendance_push')
        }),
        ('Payment Notifications', {
            'fields': ('payment_email', 'payment_sms', 'payment_push')
        }),
        ('General Notifications', {
            'fields': ('general_email', 'general_sms', 'general_push')
        }),
        ('Academic Notifications', {
            'fields': ('academic_email', 'academic_sms', 'academic_push')
        }),
        ('Emergency Notifications', {
            'fields': ('emergency_email', 'emergency_sms', 'emergency_push')
        }),
    )
    
    def attendance_channels(self, obj):
        """Display attendance channels"""
        channels = []
        if obj.attendance_email:
            channels.append('📧')
        if obj.attendance_sms:
            channels.append('📱')
        if obj.attendance_push:
            channels.append('🔔')
        return ' '.join(channels) if channels else '-'
    attendance_channels.short_description = 'Attendance'
    
    def payment_channels(self, obj):
        """Display payment channels"""
        channels = []
        if obj.payment_email:
            channels.append('📧')
        if obj.payment_sms:
            channels.append('📱')
        if obj.payment_push:
            channels.append('🔔')
        return ' '.join(channels) if channels else '-'
    payment_channels.short_description = 'Payment'
    
    def general_channels(self, obj):
        """Display general channels"""
        channels = []
        if obj.general_email:
            channels.append('📧')
        if obj.general_sms:
            channels.append('📱')
        if obj.general_push:
            channels.append('🔔')
        return ' '.join(channels) if channels else '-'
    general_channels.short_description = 'General'