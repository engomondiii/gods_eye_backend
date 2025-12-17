from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.guardians.models import Guardian, GuardianLinkRequest, GuardianApproval


class GuardianApprovalInline(admin.TabularInline):
    model = GuardianApproval
    extra = 0
    readonly_fields = ['guardian', 'approved', 'approved_at', 'notes']
    can_delete = False


@admin.register(Guardian)
class GuardianAdmin(admin.ModelAdmin):
    list_display = [
        'full_name', 'user_email', 'user_phone', 
        'is_verified', 'student_count', 'created_at'
    ]
    list_filter = ['is_verified', 'created_at']
    search_fields = [
        'user__first_name', 'user__last_name', 'user__email', 
        'user__phone', 'alternate_phone'
    ]
    readonly_fields = ['created_at', 'updated_at', 'verified_at', 'verified_by']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Contact Information', {
            'fields': ('alternate_phone', 'address')
        }),
        ('Emergency Contact', {
            'fields': (
                'emergency_contact_name', 'emergency_contact_phone',
                'emergency_contact_relationship'
            )
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_at', 'verified_by')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email'
    
    def user_phone(self, obj):
        return obj.user.phone
    user_phone.short_description = 'Phone'
    
    def student_count(self, obj):
        return obj.student_links.count()
    student_count.short_description = 'Students'


@admin.register(GuardianLinkRequest)
class GuardianLinkRequestAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'guardian', 'relationship', 'status_badge',
        'requires_teacher_approval', 'teacher_approved', 'is_expired', 'created_at'
    ]
    list_filter = ['status', 'requires_teacher_approval', 'teacher_approved', 'created_at']
    search_fields = [
        'student__first_name', 'student__last_name',
        'guardian__user__first_name', 'guardian__user__last_name'
    ]
    readonly_fields = ['created_at', 'updated_at', 'expires_at', 'is_expired']
    
    fieldsets = (
        ('Request Information', {
            'fields': ('student', 'guardian', 'relationship', 'status')
        }),
        ('Approval', {
            'fields': (
                'requires_teacher_approval', 'teacher_approved',
                'teacher_approved_by', 'teacher_approved_at'
            )
        }),
        ('Expiry', {
            'fields': ('expires_at', 'is_expired')
        }),
        ('Notes', {
            'fields': ('notes', 'rejection_reason')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [GuardianApprovalInline]
    
    def status_badge(self, obj):
        """Display status with color badge"""
        colors = {
            'pending': '#FFA500',
            'approved': '#28A745',
            'rejected': '#DC3545',
            'expired': '#6C757D',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#6C757D'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'


@admin.register(GuardianApproval)
class GuardianApprovalAdmin(admin.ModelAdmin):
    list_display = [
        'link_request', 'guardian', 'approved', 'approved_at', 'created_at'
    ]
    list_filter = ['approved', 'created_at']
    search_fields = [
        'guardian__user__first_name', 'guardian__user__last_name',
        'link_request__student__first_name', 'link_request__student__last_name'
    ]
    readonly_fields = ['created_at', 'updated_at', 'approved_at']