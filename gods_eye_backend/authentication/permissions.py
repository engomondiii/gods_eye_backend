from rest_framework import permissions


class IsSuperAdmin(permissions.BasePermission):
    """
    Permission class for Super Admin only
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.is_superadmin
        )


class IsSchoolAdmin(permissions.BasePermission):
    """
    Permission class for School Admin only
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.is_school_admin
        )


class IsTeacher(permissions.BasePermission):
    """
    Permission class for Teacher only
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.is_teacher
        )


class IsGuardian(permissions.BasePermission):
    """
    Permission class for Guardian only
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.is_guardian
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission class for owner of object or admin
    """
    def has_object_permission(self, request, view, obj):
        # Super admin has all permissions
        if request.user.is_superadmin:
            return True
        
        # Check if user is the owner
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return obj == request.user


class IsSchoolMember(permissions.BasePermission):
    """
    Permission class for school members (School Admin, Teachers)
    """
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            (request.user.is_superadmin or 
             request.user.is_school_admin or 
             request.user.is_teacher)
        )


class IsSameSchool(permissions.BasePermission):
    """
    Permission class to check if users belong to the same school
    """
    def has_object_permission(self, request, view, obj):
        # Super admin can access everything
        if request.user.is_superadmin:
            return True
        
        # Check if both users have schools
        if not request.user.school:
            return False
        
        # Check if object has a school attribute
        if hasattr(obj, 'school'):
            return obj.school == request.user.school
        
        # Check if object is a user with a school
        if isinstance(obj, type(request.user)) and obj.school:
            return obj.school == request.user.school
        
        return False