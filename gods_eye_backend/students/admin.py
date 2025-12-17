from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.students.models import Student, GuardianStudentLink


class GuardianStudentLinkInline(admin.TabularInline):
    model = GuardianStudentLink
    extra = 1
    fields = ['guardian', 'relationship', 'is_primary', 'linked_at']
    readonly_fields = ['linked_at']
    
    def get_max_num(self, request, obj=None, **kwargs):
        """Maximum 5 guardians per student"""
        return 5


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = [
        'full_name', 'admission_number', 'upi_number', 'school',
        'grade_badge', 'stream', 'age', 'guardian_count', 'is_active'
    ]
    list_filter = [
        'is_active', 'school', 'education_level', 'current_grade',
        'gender', 'has_special_needs', 'current_term'
    ]
    search_fields = [
        'first_name', 'middle_name', 'last_name', 'admission_number',
        'upi_number', 'birth_certificate_number'
    ]
    readonly_fields = ['age', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Personal Information', {
            'fields': (
                'first_name', 'middle_name', 'last_name', 'date_of_birth',
                'age', 'gender', 'birth_certificate_number', 'photo'
            )
        }),
        ('School Information', {
            'fields': (
                'school', 'county', 'education_level', 'current_grade',
                'stream', 'admission_number', 'upi_number', 'year_of_admission',
                'current_term'
            )
        }),
        ('House System', {
            'fields': ('house_name', 'house_color'),
            'classes': ('collapse',)
        }),
        ('Special Needs', {
            'fields': ('has_special_needs', 'special_needs_description'),
            'classes': ('collapse',)
        }),
        ('Biometric Data', {
            'fields': ('fingerprint_id', 'qr_code', 'face_data'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [GuardianStudentLinkInline]
    
    actions = ['activate_students', 'deactivate_students']
    
    def grade_badge(self, obj):
        """Display grade with badge"""
        return format_html(
            '<span style="background-color: #2196F3; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            obj.get_current_grade_display()
        )
    grade_badge.short_description = 'Grade'
    
    def guardian_count(self, obj):
        """Display number of guardians"""
        count = obj.guardian_links.count()
        color = '#28A745' if count > 0 else '#DC3545'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            count
        )
    guardian_count.short_description = 'Guardians'
    
    def activate_students(self, request, queryset):
        """Bulk activate students"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} student(s) activated successfully.')
    activate_students.short_description = 'Activate selected students'
    
    def deactivate_students(self, request, queryset):
        """Bulk deactivate students"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} student(s) deactivated.')
    deactivate_students.short_description = 'Deactivate selected students'


@admin.register(GuardianStudentLink)
class GuardianStudentLinkAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'guardian', 'relationship_badge', 'primary_badge', 'linked_at'
    ]
    list_filter = ['relationship', 'is_primary', 'linked_at']
    search_fields = [
        'student__first_name', 'student__last_name',
        'guardian__user__first_name', 'guardian__user__last_name'
    ]
    readonly_fields = ['linked_at', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Link Information', {
            'fields': ('student', 'guardian', 'relationship', 'is_primary')
        }),
        ('Timestamps', {
            'fields': ('linked_at', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def relationship_badge(self, obj):
        """Display relationship with badge"""
        colors = {
            'parent': '#4CAF50',
            'guardian': '#2196F3',
            'father': '#FF9800',
            'mother': '#E91E63',
            'sibling': '#9C27B0',
            'relative': '#795548',
            'other': '#607D8B',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            colors.get(obj.relationship, '#6C757D'),
            obj.get_relationship_display()
        )
    relationship_badge.short_description = 'Relationship'
    
    def primary_badge(self, obj):
        """Display primary status"""
        if obj.is_primary:
            return format_html(
                '<span style="background-color: #FFD700; color: black; padding: 3px 8px; border-radius: 3px; font-weight: bold;">PRIMARY</span>'
            )
        return '-'
    primary_badge.short_description = 'Primary'