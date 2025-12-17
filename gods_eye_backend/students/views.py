from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Count
from gods_eye_backend.students.models import Student, GuardianStudentLink
from gods_eye_backend.students.serializers import (
    StudentSerializer,
    StudentDetailSerializer,
    StudentCreateSerializer,
    StudentUpdateSerializer,
    StudentStatisticsSerializer,
    GuardianStudentLinkSerializer
)
from gods_eye_backend.students.utils import get_student_statistics, generate_admission_number
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher, IsGuardian
from gods_eye_backend.core.mixins import SchoolFilterMixin


class StudentViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Student CRUD operations
    
    Endpoints:
    - GET /api/students/ - List all students (filtered by role)
    - POST /api/students/ - Create a new student
    - GET /api/students/{id}/ - Get student details
    - PUT/PATCH /api/students/{id}/ - Update student
    - DELETE /api/students/{id}/ - Delete student
    - GET /api/students/search/?q=query - Search students
    - GET /api/students/{id}/get_guardians/ - Get student's guardians
    - GET /api/students/{id}/validate_upi/?upi=XXX - Validate UPI uniqueness
    - GET /api/students/statistics_by_grade/ - Get stats by grade
    - GET /api/students/statistics_by_stream/ - Get stats by stream
    - GET /api/students/statistics/ - Get comprehensive statistics
    """
    queryset = Student.objects.select_related('school', 'county').prefetch_related('guardian_links').all()
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = [
        'school', 'county', 'education_level', 'current_grade', 
        'stream', 'gender', 'is_active', 'has_special_needs', 'house_name'
    ]
    search_fields = [
        'first_name', 'middle_name', 'last_name', 'admission_number', 
        'upi_number', 'birth_certificate_number'
    ]
    ordering_fields = ['first_name', 'last_name', 'admission_number', 'date_of_birth', 'created_at']
    ordering = ['first_name', 'last_name']
    
    def get_serializer_class(self):
        """Use appropriate serializer based on action"""
        if self.action == 'create':
            return StudentCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return StudentUpdateSerializer
        elif self.action == 'retrieve':
            return StudentDetailSerializer
        return StudentSerializer
    
    def get_permissions(self):
        """
        Super Admin: Full CRUD
        School Admin: CRUD for their school
        Teachers: CRUD for their school
        Guardians: Read only their linked students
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
            # Guardians see only their linked students
            return queryset.filter(guardian_links__guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        Search students by name, admission number, or UPI
        GET /api/students/search/?q=search_term
        """
        query = request.query_params.get('q', '')
        
        if not query:
            return Response(
                {'error': 'Search query parameter "q" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        
        students = queryset.filter(
            Q(first_name__icontains=query) |
            Q(middle_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(admission_number__icontains=query) |
            Q(upi_number__icontains=query)
        )[:20]  # Limit to 20 results
        
        serializer = StudentSerializer(students, many=True)
        return Response({
            'count': students.count(),
            'results': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def get_guardians(self, request, pk=None):
        """
        Get student's guardians
        GET /api/students/{id}/get_guardians/
        """
        student = self.get_object()
        links = student.guardian_links.select_related('guardian', 'guardian__user').all()
        serializer = GuardianStudentLinkSerializer(links, many=True)
        
        return Response({
            'student': student.full_name,
            'guardian_count': links.count(),
            'max_guardians': 5,
            'can_add_more': links.count() < 5,
            'guardians': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def get_payments(self, request, pk=None):
        """
        Get student's payment requests
        GET /api/students/{id}/get_payments/
        """
        student = self.get_object()
        
        # TODO: This will be implemented in Phase 7 (Payments)
        return Response({
            'student': student.full_name,
            'message': 'Payment data will be available after payments module is implemented'
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def get_attendance(self, request, pk=None):
        """
        Get student's attendance records
        GET /api/students/{id}/get_attendance/
        """
        student = self.get_object()
        
        # TODO: This will be implemented in Phase 6 (Attendance)
        return Response({
            'student': student.full_name,
            'message': 'Attendance data will be available after attendance module is implemented'
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def get_qr_code(self, request, pk=None):
        """
        Get or generate student's QR code
        GET /api/students/{id}/get_qr_code/
        """
        student = self.get_object()
        
        # TODO: This will be implemented in Phase 6 (QR Codes)
        return Response({
            'student': student.full_name,
            'qr_code': student.qr_code,
            'message': 'QR code generation will be available after QR codes module is implemented'
        }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def validate_upi(self, request, pk=None):
        """
        Validate UPI number uniqueness
        GET /api/students/{id}/validate_upi/?upi=UPI_NUMBER
        """
        upi = request.query_params.get('upi', '')
        
        if not upi:
            return Response(
                {'error': 'UPI parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        student = self.get_object()
        exists = Student.objects.filter(upi_number=upi).exclude(id=student.id).exists()
        
        return Response({
            'upi': upi,
            'is_valid': not exists,
            'message': 'UPI is already in use' if exists else 'UPI is available'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def validate_upi_new(self, request):
        """
        Validate UPI for new student
        POST /api/students/validate_upi_new/
        Body: {"upi": "UPI_NUMBER"}
        """
        upi = request.data.get('upi', '')
        
        if not upi:
            return Response(
                {'error': 'UPI is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        exists = Student.objects.filter(upi_number=upi).exists()
        
        return Response({
            'upi': upi,
            'is_valid': not exists,
            'message': 'UPI is already in use' if exists else 'UPI is available'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def validate_admission_number(self, request):
        """
        Validate admission number for a school
        POST /api/students/validate_admission_number/
        Body: {"admission_number": "XXX", "school": 1}
        """
        admission_number = request.data.get('admission_number', '')
        school_id = request.data.get('school')
        
        if not admission_number or not school_id:
            return Response(
                {'error': 'Both admission_number and school are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        exists = Student.objects.filter(
            school_id=school_id,
            admission_number=admission_number
        ).exists()
        
        return Response({
            'admission_number': admission_number,
            'is_valid': not exists,
            'message': 'Admission number is already in use in this school' if exists else 'Admission number is available'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def generate_admission_number(self, request):
        """
        Generate next admission number for a school
        GET /api/students/generate_admission_number/?school=1
        """
        school_id = request.query_params.get('school')
        
        if not school_id:
            return Response(
                {'error': 'School parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from gods_eye_backend.schools.models import School
        try:
            school = School.objects.get(id=school_id)
        except School.DoesNotExist:
            return Response(
                {'error': 'School not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        admission_number = generate_admission_number(school)
        
        return Response({
            'admission_number': admission_number,
            'school': school.name
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics_by_grade(self, request):
        """
        Get student count by grade
        GET /api/students/statistics_by_grade/
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        stats = queryset.values('current_grade').annotate(
            count=Count('id')
        ).order_by('current_grade')
        
        result = {}
        for item in stats:
            # Get display name for grade
            grade_code = item['current_grade']
            grade_display = dict(Student._meta.get_field('current_grade').choices).get(grade_code, grade_code)
            result[grade_display] = item['count']
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics_by_stream(self, request):
        """
        Get student count by stream
        GET /api/students/statistics_by_stream/
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        stats = queryset.exclude(stream='').values('stream').annotate(
            count=Count('id')
        ).order_by('stream')
        
        result = {item['stream']: item['count'] for item in stats}
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics_by_gender(self, request):
        """
        Get student count by gender
        GET /api/students/statistics_by_gender/
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        stats = queryset.values('gender').annotate(
            count=Count('id')
        )
        
        result = {}
        for item in stats:
            gender_display = dict(Student._meta.get_field('gender').choices).get(item['gender'], item['gender'])
            result[gender_display] = item['count']
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics_by_house(self, request):
        """
        Get student count by house
        GET /api/students/statistics_by_house/
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        stats = queryset.exclude(house_name='').values('house_name').annotate(
            count=Count('id')
        ).order_by('house_name')
        
        result = {item['house_name']: item['count'] for item in stats}
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get comprehensive student statistics
        GET /api/students/statistics/
        """
        queryset = self.filter_queryset(self.get_queryset())
        data = get_student_statistics(queryset)
        serializer = StudentStatisticsSerializer(data)
        
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def by_grade_and_stream(self, request):
        """
        Get students grouped by grade and stream
        GET /api/students/by_grade_and_stream/
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        # Group by grade and stream
        result = {}
        grades = queryset.values_list('current_grade', flat=True).distinct()
        
        for grade in grades:
            grade_display = dict(Student._meta.get_field('current_grade').choices).get(grade, grade)
            grade_students = queryset.filter(current_grade=grade)
            
            streams = grade_students.values_list('stream', flat=True).distinct()
            
            result[grade_display] = {}
            for stream in streams:
                stream_key = stream if stream else 'No Stream'
                count = grade_students.filter(stream=stream).count()
                result[grade_display][stream_key] = count
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """
        Get recently added students
        GET /api/students/recent/?limit=10
        """
        limit = int(request.query_params.get('limit', 10))
        queryset = self.filter_queryset(self.get_queryset())
        
        recent_students = queryset.order_by('-created_at')[:limit]
        serializer = StudentSerializer(recent_students, many=True)
        
        return Response({
            'count': recent_students.count(),
            'students': serializer.data
        }, status=status.HTTP_200_OK)


class GuardianStudentLinkViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Guardian-Student Link operations
    
    Endpoints:
    - GET /api/students/guardian-links/ - List all links
    - POST /api/students/guardian-links/ - Create a link
    - GET /api/students/guardian-links/{id}/ - Get link details
    - PUT/PATCH /api/students/guardian-links/{id}/ - Update link
    - DELETE /api/students/guardian-links/{id}/ - Delete link
    """
    queryset = GuardianStudentLink.objects.select_related('guardian', 'student', 'guardian__user').all()
    serializer_class = GuardianStudentLinkSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['guardian', 'student', 'relationship', 'is_primary']
    
    def get_permissions(self):
        """Only school staff can manage links directly"""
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
            # Guardians see only their own links
            return queryset.filter(guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            # School staff see links for their school's students
            return queryset.filter(student__school=user.school)
        
        return queryset.none()
    
    def perform_create(self, serializer):
        """Validate max 5 guardians before creating"""
        student = serializer.validated_data['student']
        existing_count = GuardianStudentLink.objects.filter(student=student).count()
        
        if existing_count >= 5:
            from rest_framework.exceptions import ValidationError
            raise ValidationError('A student cannot have more than 5 guardians')
        
        serializer.save()