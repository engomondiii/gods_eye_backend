from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from gods_eye_backend.authentication.models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Custom admin for CustomUser model"""
    
    list_display = [
        'username', 'email', 'get_full_name', 'role_badge',
        'school', 'is_active', 'date_joined'
    ]
    
    list_filter = [
        'is_active', 'is_superadmin', 'is_school_admin', 
        'is_teacher', 'is_guardian', 'school', 'date_joined'
    ]
    
    search_fields = [
        'username', 'email', 'first_name', 'middle_name', 
        'last_name', 'phone'
    ]
    
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {
            'fields': ('username', 'password')
        }),
        ('Personal Info', {
            'fields': ('first_name', 'middle_name', 'last_name', 'email', 'phone', 'profile_photo', 'bio')
        }),
        ('Roles', {
            'fields': ('is_superadmin', 'is_school_admin', 'is_teacher', 'is_guardian'),
            'description': 'Select one or more roles for this user'
        }),
        ('School', {
            'fields': ('school',),
            'description': 'Assign school (not applicable for Super Admin and Guardians)'
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'password1', 'password2',
                'first_name', 'middle_name', 'last_name', 'phone',
                'is_superadmin', 'is_school_admin', 'is_teacher', 'is_guardian',
                'school', 'is_active', 'is_staff'
            ),
        }),
    )
    
    readonly_fields = ['date_joined', 'last_login', 'created_at', 'updated_at']
    
    def get_full_name(self, obj):
        """Display full name in list view"""
        return obj.get_full_name()
    get_full_name.short_description = 'Full Name'
    
    def role_badge(self, obj):
        """Display role with color badge"""
        role = obj.get_role_display()
        colors = {
            'Super Admin': '#DC3545',
            'School Admin': '#FF9800',
            'Teacher': '#2196F3',
            'Guardian': '#4CAF50',
            'No Role Assigned': '#6C757D',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(role, '#6C757D'),
            role
        )
    role_badge.short_description = 'Role'