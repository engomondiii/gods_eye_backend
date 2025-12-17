from rest_framework import viewsets, permissions
from gods_eye_backend.authentication.models import CustomUser
from gods_eye_backend.users.serializers import UserManagementSerializer
from gods_eye_backend.authentication.permissions import IsSuperAdmin

class UserManagementViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing users (Super Admin only)
    """
    queryset = CustomUser.objects.all()
    serializer_class = UserManagementSerializer
    permission_classes = [IsSuperAdmin]
    
    filterset_fields = ['is_active', 'is_superadmin', 'is_school_admin', 'is_teacher', 'is_guardian', 'school']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone']
    ordering_fields = ['username', 'email', 'date_joined', 'last_login']
    ordering = ['-date_joined']