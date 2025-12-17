from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count
from gods_eye_backend.teachers.models import Teacher, ClassAssignment
from gods_eye_backend.teachers.serializers import (
    TeacherSerializer,
    TeacherDetailSerializer,
    TeacherCreateSerializer,
    ClassAssignmentSerializer,
    TeacherStatisticsSerializer
)
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher
from gods_eye_backend.core.mixins import SchoolFilterMixin


class TeacherViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Teacher CRUD operations
    """
    queryset = Teacher.objects.select_related('user', 'school').prefetch_related('class_assignments').all()
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['school', 'is_active', 'subject_specialization']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'employee_number']
    ordering_fields = ['user__first_name', 'user__last_name', 'hired_date', 'created_at']
    ordering = ['user__first_name']
    
    def get_serializer_class(self):
        """Use appropriate serializer based on action"""
        if self.action == 'create':
            return TeacherCreateSerializer
        elif self.action == 'retrieve':
            return TeacherDetailSerializer
        return TeacherSerializer
    
    def get_permissions(self):
        """
        Super Admin: Full CRUD
        School Admin: CRUD for their school
        Teachers: Read only
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSuperAdmin() | IsSchoolAdmin()]
        return [permissions.IsAuthenticated()]
    
    @action(detail=True, methods=['get'])
    def get_classes(self, request, pk=None):
        """
        Get teacher's class assignments
        GET /api/teachers/{id}/get_classes/
        """
        teacher = self.get_object()
        assignments = teacher.class_assignments.all()
        serializer = ClassAssignmentSerializer(assignments, many=True)
        
        return Response({
            'teacher': teacher.full_name,
            'total_classes': assignments.count(),
            'assignments': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def get_students(self, request, pk=None):
        """
        Get students taught by this teacher
        GET /api/teachers/{id}/get_students/
        """
        teacher = self.get_object()
        
        # Get unique grades and streams from class assignments
        assignments = teacher.class_assignments.values('grade', 'stream').distinct()
        
        # TODO: Query students based on grade and stream
        # This will be implemented when Student model is ready
        
        return Response({
            'teacher': teacher.full_name,
            'classes': list(assignments),
            'message': 'Student data will be available after students are linked to classes'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get teacher statistics
        GET /api/teachers/statistics/
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        total_teachers = queryset.count()
        active_teachers = queryset.filter(is_active=True).count()
        inactive_teachers = queryset.filter(is_active=False).count()
        
        # Teachers by subject
        teachers_by_subject = {}
        subject_counts = queryset.values('subject_specialization').annotate(
            count=Count('id')
        ).order_by('-count')
        
        for item in subject_counts:
            subject = item['subject_specialization'] or 'Not Specified'
            teachers_by_subject[subject] = item['count']
        
        # Total class assignments
        total_class_assignments = ClassAssignment.objects.filter(
            teacher__in=queryset
        ).count()
        
        data = {
            'total_teachers': total_teachers,
            'active_teachers': active_teachers,
            'inactive_teachers': inactive_teachers,
            'teachers_by_subject': teachers_by_subject,
            'total_class_assignments': total_class_assignments
        }
        
        serializer = TeacherStatisticsSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ClassAssignmentViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Class Assignment CRUD operations
    """
    queryset = ClassAssignment.objects.select_related('teacher', 'teacher__user', 'teacher__school').all()
    serializer_class = ClassAssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['teacher', 'grade', 'stream', 'subject', 'academic_year', 'term', 'is_class_teacher']
    search_fields = ['teacher__user__first_name', 'teacher__user__last_name', 'subject', 'grade', 'stream']
    ordering_fields = ['grade', 'stream', 'created_at']
    ordering = ['grade', 'stream']
    
    def get_permissions(self):
        """
        Super Admin: Full CRUD
        School Admin: CRUD for their school
        Teachers: Read only
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSuperAdmin() | IsSchoolAdmin()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter by school"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(teacher__school=user.school)
        
        return queryset.none()