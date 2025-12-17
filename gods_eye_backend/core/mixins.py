from django.db import models

class TimestampMixin(models.Model):
    """Add created_at and updated_at timestamps to models"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True

class SchoolFilterMixin:
    """Filter queryset by user's school for school-specific views"""
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        if user.is_superadmin:
            return queryset
        elif user.is_school_admin or user.is_teacher:
            if hasattr(user, 'school') and user.school:
                return queryset.filter(school=user.school)
        
        return queryset.none()