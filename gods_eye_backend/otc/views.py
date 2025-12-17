from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from gods_eye_backend.otc.models import OneTimeCode
from gods_eye_backend.otc.serializers import (
    OneTimeCodeSerializer,
    OTCGenerateSerializer,
    OTCVerifySerializer
)
from gods_eye_backend.students.models import Student
from gods_eye_backend.authentication.permissions import IsGuardian


class OneTimeCodeViewSet(viewsets.ModelViewSet):
    """
    ViewSet for One-Time Code operations
    
    Endpoints:
    - GET /api/otc/ - List OTC codes
    - POST /api/otc/ - Generate OTC code (Guardians only)
    - GET /api/otc/{id}/ - Get OTC details
    - POST /api/otc/generate/ - Generate OTC for student
    - POST /api/otc/verify/ - Verify and use OTC code
    - GET /api/otc/my_codes/ - Get guardian's OTC codes
    - GET /api/otc/active_codes/ - Get active OTC codes
    """
    queryset = OneTimeCode.objects.select_related('student', 'guardian', 'used_by').all()
    serializer_class = OneTimeCodeSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['student', 'guardian', 'is_active', 'is_used']
    ordering = ['-created_at']
    
    def get_permissions(self):
        """
        Generation requires guardian role
        Verification is open to all authenticated users
        """
        if self.action in ['create', 'generate']:
            return [IsGuardian()]
        elif self.action == 'verify':
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            # Guardians see only their generated codes
            return queryset.filter(guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            # School staff see codes for their school's students
            return queryset.filter(student__school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """
        Generate OTC code for a student (Guardian only)
        POST /api/otc/generate/
        Body: {"student": 1}
        """
        serializer = OTCGenerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        student_id = serializer.validated_data['student']
        
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verify guardian is linked to this student
        guardian = request.user.guardian_profile
        is_linked = student.guardian_links.filter(guardian=guardian).exists()
        
        if not is_linked:
            return Response(
                {'error': 'You are not authorized to generate OTC for this student'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Deactivate old active codes for this student
        OneTimeCode.objects.filter(
            student=student,
            is_active=True,
            is_used=False
        ).update(is_active=False)
        
        # Generate new code
        code = OneTimeCode.generate_code()
        otc = OneTimeCode.objects.create(
            student=student,
            guardian=guardian,
            code=code,
            is_active=True
        )
        
        result_serializer = OneTimeCodeSerializer(otc)
        return Response({
            'message': f'OTC generated for {student.full_name}',
            'otc': result_serializer.data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def verify(self, request):
        """
        Verify OTC code and mark attendance
        POST /api/otc/verify/
        Body: {"code": "123456"}
        """
        serializer = OTCVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        code = serializer.validated_data['code']
        
        try:
            otc = OneTimeCode.objects.get(
                code=code,
                is_active=True,
                is_used=False
            )
        except OneTimeCode.DoesNotExist:
            return Response(
                {'error': 'Invalid or already used code'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if expired
        if otc.is_expired:
            otc.is_active = False
            otc.save()
            return Response(
                {'error': 'Code has expired'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Use code (creates attendance)
        try:
            attendance_record = otc.use(used_by=request.user)
            
            from gods_eye_backend.attendance.serializers import AttendanceRecordDetailSerializer
            attendance_serializer = AttendanceRecordDetailSerializer(attendance_record)
            
            return Response({
                'message': f'{otc.student.full_name} marked as present',
                'student': {
                    'id': otc.student.id,
                    'name': otc.student.full_name,
                    'admission_number': otc.student.admission_number,
                    'grade': otc.student.grade_and_stream,
                    'photo': otc.student.photo.url if otc.student.photo else None
                },
                'attendance': attendance_serializer.data
            }, status=status.HTTP_200_OK)
            
        except ValueError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=False, methods=['get'])
    def my_codes(self, request):
        """
        Get guardian's generated OTC codes
        GET /api/otc/my_codes/
        """
        if not request.user.is_guardian:
            return Response(
                {'error': 'Only guardians can access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        guardian = request.user.guardian_profile
        codes = OneTimeCode.objects.filter(guardian=guardian).order_by('-created_at')
        
        serializer = self.get_serializer(codes, many=True)
        
        return Response({
            'count': codes.count(),
            'codes': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def active_codes(self, request):
        """
        Get active (unused, not expired) OTC codes
        GET /api/otc/active_codes/
        """
        queryset = self.filter_queryset(self.get_queryset())
        active_codes = queryset.filter(
            is_active=True,
            is_used=False,
            expires_at__gt=timezone.now()
        )
        
        serializer = self.get_serializer(active_codes, many=True)
        
        return Response({
            'count': active_codes.count(),
            'codes': serializer.data
        }, status=status.HTTP_200_OK)