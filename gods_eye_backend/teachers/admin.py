from django.contrib import admin
from gods_eye_backend.teachers.models import Teacher, ClassAssignment


class ClassAssignmentInline(admin.TabularInline):
    model = ClassAssignment
    extra = 1
    fields = ['grade', 'stream', 'subject', 'academic_year', 'term', 'is_class_teacher']


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = [
        'full_name', 'school', 'employee_number', 
        'subject_specialization', 'is_active', 'hired_date'
    ]
    list_filter = ['is_active', 'school', 'subject_specialization', 'hired_date']
    search_fields = [
        'user__first_name', 'user__last_name', 'user__email',
        'employee_number', 'subject_specialization'
    ]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('School Information', {
            'fields': ('school', 'employee_number', 'subject_specialization')
        }),
        ('Employment', {
            'fields': ('is_active', 'hired_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [ClassAssignmentInline]


@admin.register(ClassAssignment)
class ClassAssignmentAdmin(admin.ModelAdmin):
    list_display = [
        'teacher', 'grade', 'stream', 'subject', 
        'academic_year', 'term', 'is_class_teacher'
    ]
    list_filter = ['grade', 'academic_year', 'term', 'is_class_teacher']
    search_fields = [
        'teacher__user__first_name', 'teacher__user__last_name',
        'subject', 'stream'
    ]
    readonly_fields = ['created_at', 'updated_at']