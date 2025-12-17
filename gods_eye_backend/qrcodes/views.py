from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from gods_eye_backend.qrcodes.models import QRCode, QRCodeScanLog
from gods_eye_backend.qrcodes.serializers import (
    QRCodeSerializer,
    QRCodeScanSerializer,
    QRCodeScanLogSerializer
)
from gods_eye_backend.students.models import Student
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher
from gods_eye_backend.core.mixins import SchoolFilterMixin


class QRCodeViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for QR Code operations
    
    Endpoints:
    - GET /api/qrcodes/ - List QR codes
    - POST /api/qrcodes/ - Generate QR code
    - GET /api/qrcodes/{id}/ - Get QR code details
    - POST /api/qrcodes/scan/ - Scan QR code for attendance
    - POST /api/qrcodes/generate_for_student/ - Generate QR for student
    - POST /api/qrcodes/bulk_generate/ - Generate QR codes for multiple students
    - GET /api/qrcodes/by_student/?student=ID - Get student's QR codes
    """
    queryset = QRCode.objects.select_related('student').all()
    serializer_class = QRCodeSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['student', 'is_active']
    search_fields = ['student__first_name', 'student__last_name', 'code']
    ordering = ['-generated_at']
    
    def get_permissions(self):
        """
        Scanning is open to all authenticated users
        Generation requires staff permissions
        """
        if self.action == 'scan':
            return [permissions.IsAuthenticated()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSuperAdmin() | IsSchoolAdmin() | IsTeacher()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            # Guardians see QR codes for their students
            return queryset.filter(student__guardian_links__guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(student__school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['post'])
    def scan(self, request):
        """
        Scan a QR code to mark attendance
        POST /api/qrcodes/scan/
        Body: {"code": "GE-123-1704067200", "location": "Main Gate", "device_info": "iPhone 12"}
        """
        serializer = QRCodeScanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        code = serializer.validated_data['code']
        location = serializer.validated_data.get('location', '')
        device_info = serializer.validated_data.get('device_info', '')
        
        try:
            qr_code = QRCode.objects.get(code=code, is_active=True)
        except QRCode.DoesNotExist:
            # Log failed scan
            QRCodeScanLog.objects.create(
                qr_code=None,
                scanned_by=request.user,
                location=location,
                device_info=device_info,
                success=False,
                error_message='Invalid or inactive QR code'
            )
            
            return Response(
                {'error': 'Invalid or inactive QR code'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Scan QR code (creates attendance record)
        try:
            attendance_record = qr_code.scan()
            
            # Log successful scan
            QRCodeScanLog.objects.create(
                qr_code=qr_code,
                scanned_by=request.user,
                location=location,
                device_info=device_info,
                success=True
            )
            
            from gods_eye_backend.attendance.serializers import AttendanceRecordDetailSerializer
            attendance_serializer = AttendanceRecordDetailSerializer(attendance_record)
            
            return Response({
                'message': f'{qr_code.student.full_name} marked as present',
                'student': {
                    'id': qr_code.student.id,
                    'name': qr_code.student.full_name,
                    'admission_number': qr_code.student.admission_number,
                    'grade': qr_code.student.grade_and_stream,
                    'photo': qr_code.student.photo.url if qr_code.student.photo else None
                },
                'attendance': attendance_serializer.data
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            # Log failed scan
            QRCodeScanLog.objects.create(
                qr_code=qr_code,
                scanned_by=request.user,
                location=location,
                device_info=device_info,
                success=False,
                error_message=str(e)
            )
            
            return Response(
                {'error': f'Failed to mark attendance: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def generate_for_student(self, request):
        """
        Generate QR code for a specific student
        POST /api/qrcodes/generate_for_student/
        Body: {"student": 1}
        """
        student_id = request.data.get('student')
        
        if not student_id:
            return Response(
                {'error': 'student ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Deactivate old QR codes
        QRCode.objects.filter(student=student).update(is_active=False)
        
        # Generate new QR code
        code = QRCode.generate_code(student)
        qr_code = QRCode.objects.create(
            student=student,
            code=code,
            is_active=True
        )
        
        # Update student's qr_code field
        student.qr_code = code
        student.save()
        
        serializer = QRCodeSerializer(qr_code)
        return Response({
            'message': f'QR code generated for {student.full_name}',
            'qr_code': serializer.data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def bulk_generate(self, request):
        """
        Generate QR codes for multiple students
        POST /api/qrcodes/bulk_generate/
        Body: {"students": [1, 2, 3, 4, 5]}
        """
        student_ids = request.data.get('students', [])
        
        if not student_ids:
            return Response(
                {'error': 'students list is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        students = Student.objects.filter(id__in=student_ids)
        
        generated_count = 0
        qr_codes = []
        
        for student in students:
            # Deactivate old QR codes
            QRCode.objects.filter(student=student).update(is_active=False)
            
            # Generate new QR code
            code = QRCode.generate_code(student)
            qr_code = QRCode.objects.create(
                student=student,
                code=code,
                is_active=True
            )
            
            # Update student's qr_code field
            student.qr_code = code
            student.save()
            
            qr_codes.append(qr_code)
            generated_count += 1
        
        serializer = QRCodeSerializer(qr_codes, many=True)
        return Response({
            'message': f'Generated {generated_count} QR codes',
            'count': generated_count,
            'qr_codes': serializer.data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def by_student(self, request):
        """
        Get QR codes for a specific student
        GET /api/qrcodes/by_student/?student=1
        """
        student_id = request.query_params.get('student')
        
        if not student_id:
            return Response(
                {'error': 'student parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        qr_codes = self.filter_queryset(self.get_queryset()).filter(student_id=student_id)
        serializer = self.get_serializer(qr_codes, many=True)
        
        return Response({
            'count': qr_codes.count(),
            'qr_codes': serializer.data
        }, status=status.HTTP_200_OK)


class QRCodeScanLogViewSet(SchoolFilterMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for QR Code Scan Logs (read-only)
    """
    queryset = QRCodeScanLog.objects.select_related('qr_code', 'qr_code__student', 'scanned_by').all()
    serializer_class = QRCodeScanLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['qr_code', 'success', 'scanned_by']
    ordering = ['-scanned_at']
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(qr_code__student__school=user.school)
        
        return queryset.none()