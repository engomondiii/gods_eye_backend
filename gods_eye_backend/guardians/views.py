from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q, Count
from gods_eye_backend.guardians.models import Guardian, GuardianLinkRequest, GuardianApproval
from gods_eye_backend.guardians.serializers import (
    GuardianSerializer,
    GuardianDetailSerializer,
    GuardianCreateSerializer,
    GuardianLinkRequestSerializer,
    GuardianLinkRequestDetailSerializer,
    GuardianApprovalSerializer,
    GuardianDashboardSerializer
)
from gods_eye_backend.students.models import GuardianStudentLink
from gods_eye_backend.students.serializers import StudentSerializer
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher, IsGuardian


class GuardianViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Guardian CRUD operations
    """
    queryset = Guardian.objects.select_related('user').prefetch_related('student_links').all()
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['is_verified']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'user__phone']
    ordering_fields = ['user__first_name', 'user__last_name', 'created_at']
    ordering = ['user__first_name']
    
    def get_serializer_class(self):
        """Use appropriate serializer based on action"""
        if self.action == 'create':
            return GuardianCreateSerializer
        elif self.action == 'retrieve':
            return GuardianDetailSerializer
        return GuardianSerializer
    
    def get_permissions(self):
        """
        Super Admin: Full CRUD
        School Admin: CRUD for guardians linked to their school students
        Teachers: CRUD for guardians linked to their school students
        Guardians: Read only their own profile
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSuperAdmin() | IsSchoolAdmin() | IsTeacher()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            # Guardians see only their own profile
            return queryset.filter(user=user)
        elif hasattr(user, 'school') and user.school:
            # School staff see guardians linked to their school's students
            return queryset.filter(
                student_links__student__school=user.school
            ).distinct()
        
        return queryset.none()
    
    @action(detail=False, methods=['get'], permission_classes=[IsGuardian])
    def my_students(self, request):
        """
        Get guardian's linked students
        GET /api/guardians/my_students/
        """
        guardian = request.user.guardian_profile
        links = guardian.student_links.select_related('student').all()
        
        students_data = []
        for link in links:
            student_data = StudentSerializer(link.student).data
            student_data['relationship'] = link.relationship
            student_data['is_primary'] = link.is_primary
            students_data.append(student_data)
        
        return Response({
            'guardian': guardian.full_name,
            'student_count': len(students_data),
            'students': students_data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def student_details(self, request, pk=None):
        """
        Get detailed info for a specific student
        GET /api/guardians/{id}/student_details/?student_id=X
        """
        guardian = self.get_object()
        student_id = request.query_params.get('student_id')
        
        if not student_id:
            return Response(
                {'error': 'student_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verify guardian is linked to this student
        link = guardian.student_links.filter(student_id=student_id).first()
        
        if not link:
            return Response(
                {'error': 'Guardian is not linked to this student'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        student_data = StudentSerializer(link.student).data
        student_data['relationship'] = link.relationship
        student_data['is_primary'] = link.is_primary
        
        return Response(student_data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'], permission_classes=[IsGuardian])
    def pending_approvals(self, request):
        """
        Get pending approval requests for guardian
        GET /api/guardians/pending_approvals/
        """
        guardian = request.user.guardian_profile
        
        # Get pending approvals
        pending = GuardianApproval.objects.filter(
            guardian=guardian,
            approved=False,
            link_request__status='pending'
        ).select_related('link_request', 'link_request__student', 'link_request__guardian')
        
        serializer = GuardianApprovalSerializer(pending, many=True)
        
        return Response({
            'count': pending.count(),
            'approvals': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'], permission_classes=[IsGuardian])
    def dashboard(self, request):
        """
        Get guardian dashboard data
        GET /api/guardians/dashboard/
        """
        guardian = request.user.guardian_profile
        
        # Total students
        total_students = guardian.student_links.count()
        
        # Pending link requests initiated by this guardian
        pending_link_requests = GuardianLinkRequest.objects.filter(
            guardian=guardian,
            status='pending'
        ).count()
        
        # Pending approvals this guardian needs to give
        pending_approvals = GuardianApproval.objects.filter(
            guardian=guardian,
            approved=False,
            link_request__status='pending'
        ).count()
        
        # Recent students (last 5)
        recent_links = guardian.student_links.select_related('student').order_by('-linked_at')[:5]
        recent_students = [
            {
                'id': link.student.id,
                'name': link.student.full_name,
                'grade': link.student.get_current_grade_display(),
                'relationship': link.get_relationship_display()
            }
            for link in recent_links
        ]
        
        data = {
            'total_students': total_students,
            'pending_link_requests': pending_link_requests,
            'pending_approvals': pending_approvals,
            'recent_students': recent_students
        }
        
        serializer = GuardianDashboardSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)


class GuardianLinkRequestViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Guardian Link Request operations
    """
    queryset = GuardianLinkRequest.objects.select_related(
        'student', 'guardian', 'guardian__user'
    ).prefetch_related('approvals').all()
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['student', 'guardian', 'status', 'requires_teacher_approval']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        """Use appropriate serializer based on action"""
        if self.action == 'retrieve':
            return GuardianLinkRequestDetailSerializer
        return GuardianLinkRequestSerializer
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            # Guardians see requests they initiated or need to approve
            return queryset.filter(
                Q(guardian__user=user) |
                Q(approvals__guardian__user=user)
            ).distinct()
        elif hasattr(user, 'school') and user.school:
            # School staff see requests for their school's students
            return queryset.filter(student__school=user.school)
        
        return queryset.none()
    
    def perform_create(self, serializer):
        """Create link request with approval workflow"""
        student = serializer.validated_data['student']
        guardian = serializer.validated_data['guardian']
        
        # Check if this is the first guardian
        existing_guardian_count = student.guardian_links.count()
        
        if existing_guardian_count == 0:
            # First guardian - auto-approve and create link directly
            link_request = serializer.save(status='approved')
            
            # Create the actual link
            GuardianStudentLink.objects.create(
                guardian=guardian,
                student=student,
                relationship=link_request.relationship,
                is_primary=True
            )
        else:
            # Subsequent guardians - requires approval workflow
            link_request = serializer.save(
                requires_teacher_approval=True
            )
            
            # Create approval records for all existing guardians
            existing_guardians = Guardian.objects.filter(
                student_links__student=student
            ).distinct()
            
            for existing_guardian in existing_guardians:
                GuardianApproval.objects.create(
                    link_request=link_request,
                    guardian=existing_guardian
                )
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """
        Approve a link request (by guardian)
        POST /api/guardians/link-requests/{id}/approve/
        Body: {"notes": "optional notes"}
        """
        link_request = self.get_object()
        
        # Check if user is a guardian
        if not request.user.is_guardian:
            return Response(
                {'error': 'Only guardians can approve link requests'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        guardian = request.user.guardian_profile
        
        # Find the approval record
        approval = link_request.approvals.filter(guardian=guardian).first()
        
        if not approval:
            return Response(
                {'error': 'You are not authorized to approve this request'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if approval.approved:
            return Response(
                {'error': 'You have already approved this request'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Approve
        approval.approved = True
        approval.approved_at = timezone.now()
        approval.notes = request.data.get('notes', '')
        approval.save()
        
        # Check if all approvals are complete
        progress = link_request.get_approval_progress()
        
        if progress['is_complete']:
            # All approvals received - create the link
            link_request.status = 'approved'
            link_request.save()
            
            # Create the actual guardian-student link
            GuardianStudentLink.objects.create(
                guardian=link_request.guardian,
                student=link_request.student,
                relationship=link_request.relationship,
                is_primary=False
            )
        
        serializer = GuardianLinkRequestDetailSerializer(link_request)
        return Response({
            'message': 'Link request approved successfully',
            'link_request': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """
        Reject a link request (by guardian)
        POST /api/guardians/link-requests/{id}/reject/
        Body: {"notes": "reason for rejection"}
        """
        link_request = self.get_object()
        
        # Check if user is a guardian
        if not request.user.is_guardian:
            return Response(
                {'error': 'Only guardians can reject link requests'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        guardian = request.user.guardian_profile
        
        # Find the approval record
        approval = link_request.approvals.filter(guardian=guardian).first()
        
        if not approval:
            return Response(
                {'error': 'You are not authorized to reject this request'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Reject the entire request
        link_request.status = 'rejected'
        link_request.rejection_reason = request.data.get('notes', 'Rejected by guardian')
        link_request.save()
        
        serializer = GuardianLinkRequestDetailSerializer(link_request)
        return Response({
            'message': 'Link request rejected',
            'link_request': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'], permission_classes=[IsTeacher | IsSchoolAdmin])
    def teacher_approve(self, request, pk=None):
        """
        Teacher approves a link request
        POST /api/guardians/link-requests/{id}/teacher_approve/
        """
        link_request = self.get_object()
        
        if not link_request.requires_teacher_approval:
            return Response(
                {'error': 'This request does not require teacher approval'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if link_request.teacher_approved:
            return Response(
                {'error': 'Request already approved by teacher'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get teacher profile if user is a teacher
        teacher = None
        if request.user.is_teacher and hasattr(request.user, 'teacher_profile'):
            teacher = request.user.teacher_profile
        
        # Approve
        link_request.teacher_approved = True
        link_request.teacher_approved_by = teacher
        link_request.teacher_approved_at = timezone.now()
        link_request.save()
        
        # Check if all approvals are complete
        progress = link_request.get_approval_progress()
        
        if progress['is_complete']:
            # All approvals received - create the link
            link_request.status = 'approved'
            link_request.save()
            
            # Create the actual guardian-student link
            GuardianStudentLink.objects.create(
                guardian=link_request.guardian,
                student=link_request.student,
                relationship=link_request.relationship,
                is_primary=False
            )
        
        serializer = GuardianLinkRequestDetailSerializer(link_request)
        return Response({
            'message': 'Link request approved by teacher',
            'link_request': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def get_approval_progress(self, request, pk=None):
        """
        Get approval progress for a link request
        GET /api/guardians/link-requests/{id}/get_approval_progress/
        """
        link_request = self.get_object()
        progress = link_request.get_approval_progress()
        
        # Get individual approvals
        approvals = link_request.approvals.select_related('guardian', 'guardian__user').all()
        approval_details = []
        
        for approval in approvals:
            approval_details.append({
                'guardian_name': approval.guardian.full_name,
                'approved': approval.approved,
                'approved_at': approval.approved_at,
                'notes': approval.notes
            })
        
        return Response({
            'progress': progress,
            'approvals': approval_details,
            'teacher_approval_required': link_request.requires_teacher_approval,
            'teacher_approved': link_request.teacher_approved,
            'teacher_approved_at': link_request.teacher_approved_at
        }, status=status.HTTP_200_OK)