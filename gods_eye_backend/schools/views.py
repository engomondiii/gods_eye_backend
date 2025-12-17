from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from gods_eye_backend.schools.models import School, SchoolSettings
from gods_eye_backend.schools.serializers import (
    SchoolSerializer,
    SchoolDetailSerializer,
    SchoolSettingsSerializer,
    SchoolApprovalSerializer
)
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin
from gods_eye_backend.core.mixins import SchoolFilterMixin


class SchoolViewSet(viewsets.ModelViewSet):
    """
    ViewSet for School CRUD operations
    """
    queryset = School.objects.select_related('county', 'approved_by', 'settings').all()
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['county', 'approval_status', 'is_active']
    search_fields = ['name', 'nemis_code', 'email']
    ordering_fields = ['name', 'created_at', 'approved_at']
    ordering = ['name']
    
    def get_serializer_class(self):
        """Use detailed serializer for retrieve action"""
        if self.action == 'retrieve':
            return SchoolDetailSerializer
        return SchoolSerializer
    
    def get_permissions(self):
        """
        Super Admin: Full CRUD + Approval actions
        School Admin: Read only their own school
        Teachers: Read only their own school
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'approve_school', 'reject_school']:
            return [IsSuperAdmin()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter queryset based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(id=user.school.id)
        
        return queryset.none()
    
    @action(detail=True, methods=['post'], permission_classes=[IsSuperAdmin])
    def approve_school(self, request, pk=None):
        """
        Approve a school (Super Admin only)
        POST /api/schools/{id}/approve_school/
        """
        school = self.get_object()
        
        if school.approval_status == 'approved':
            return Response(
                {'error': 'School is already approved'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        school.approval_status = 'approved'
        school.approved_by = request.user
        school.approved_at = timezone.now()
        school.rejection_reason = ''
        school.save()
        
        serializer = SchoolDetailSerializer(school)
        return Response({
            'message': f'School "{school.name}" has been approved',
            'school': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'], permission_classes=[IsSuperAdmin])
    def reject_school(self, request, pk=None):
        """
        Reject a school (Super Admin only)
        POST /api/schools/{id}/reject_school/
        Body: {"rejection_reason": "Reason for rejection"}
        """
        school = self.get_object()
        serializer = SchoolApprovalSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        rejection_reason = serializer.validated_data.get('rejection_reason', '')
        
        if not rejection_reason:
            return Response(
                {'error': 'Rejection reason is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        school.approval_status = 'rejected'
        school.approved_by = None
        school.approved_at = None
        school.rejection_reason = rejection_reason
        school.save()
        
        serializer = SchoolDetailSerializer(school)
        return Response({
            'message': f'School "{school.name}" has been rejected',
            'school': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'], permission_classes=[IsSuperAdmin])
    def get_statistics(self, request):
        """
        Get school statistics (Super Admin only)
        GET /api/schools/get_statistics/
        """
        total_schools = School.objects.count()
        pending_schools = School.objects.filter(approval_status='pending').count()
        approved_schools = School.objects.filter(approval_status='approved').count()
        rejected_schools = School.objects.filter(approval_status='rejected').count()
        active_schools = School.objects.filter(is_active=True).count()
        
        return Response({
            'total_schools': total_schools,
            'pending_schools': pending_schools,
            'approved_schools': approved_schools,
            'rejected_schools': rejected_schools,
            'active_schools': active_schools,
        }, status=status.HTTP_200_OK)


class SchoolSettingsViewSet(viewsets.ModelViewSet):
    """
    ViewSet for School Settings
    Only retrieve and update (settings are auto-created)
    """
    queryset = SchoolSettings.objects.all()
    serializer_class = SchoolSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'put', 'patch']  # No create/delete
    
    def get_permissions(self):
        """
        Super Admin: Can view all school settings
        School Admin: Can only view/update their own school settings
        """
        if self.action in ['update', 'partial_update']:
            return [IsSchoolAdmin() | IsSuperAdmin()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter queryset based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()