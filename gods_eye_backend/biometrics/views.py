from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from gods_eye_backend.biometrics.models import BiometricRecord, BiometricScanLog
from gods_eye_backend.biometrics.serializers import (
    BiometricRecordSerializer,
    BiometricEnrollSerializer,
    BiometricVerifySerializer,
    BiometricScanLogSerializer
)
from gods_eye_backend.students.models import Student
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher
from gods_eye_backend.core.mixins import SchoolFilterMixin
import hashlib


class BiometricRecordViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Biometric Record operations
    
    Endpoints:
    - GET /api/biometrics/ - List biometric records
    - POST /api/biometrics/ - Create biometric record
    - GET /api/biometrics/{id}/ - Get biometric details
    - PUT/PATCH /api/biometrics/{id}/ - Update biometric
    - DELETE /api/biometrics/{id}/ - Delete biometric
    - POST /api/biometrics/enroll/ - Enroll biometric data
    - POST /api/biometrics/verify/ - Verify biometric for attendance
    - GET /api/biometrics/by_student/?student=ID - Get student's biometrics
    """
    queryset = BiometricRecord.objects.select_related('student', 'enrolled_by').all()
    serializer_class = BiometricRecordSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['student', 'biometric_type', 'is_active']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']
    ordering = ['-enrolled_at']
    
    def get_permissions(self):
        """
        Enrollment and deletion require staff permissions
        Verification is open to all authenticated users
        """
        if self.action == 'verify':
            return [permissions.IsAuthenticated()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy', 'enroll']:
            return [IsSuperAdmin() | IsSchoolAdmin() | IsTeacher()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            # Guardians see biometrics for their students
            return queryset.filter(student__guardian_links__guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(student__school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['post'])
    def enroll(self, request):
        """
        Enroll biometric data for a student
        POST /api/biometrics/enroll/
        Body: {
            "student": 1,
            "biometric_type": "fingerprint",
            "fingerprint_template": "base64_encoded_data"
        }
        OR
        Body: {
            "student": 1,
            "biometric_type": "face",
            "face_encoding": "base64_encoded_vector",
            "face_image": <file>
        }
        """
        serializer = BiometricEnrollSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        student_id = serializer.validated_data['student']
        biometric_type = serializer.validated_data['biometric_type']
        
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Deactivate old biometric records of same type
        BiometricRecord.objects.filter(
            student=student,
            biometric_type=biometric_type
        ).update(is_active=False)
        
        # Create new biometric record
        biometric_data = {
            'student': student,
            'biometric_type': biometric_type,
            'enrolled_by': request.user,
            'is_active': True
        }
        
        if biometric_type == 'fingerprint':
            fingerprint_template = serializer.validated_data.get('fingerprint_template', '')
            if fingerprint_template:
                biometric_data['fingerprint_template'] = fingerprint_template
                # Generate hash for quick lookup
                biometric_data['fingerprint_hash'] = hashlib.sha256(
                    fingerprint_template.encode()
                ).hexdigest()
                
                # Update student's fingerprint_id
                student.fingerprint_id = biometric_data['fingerprint_hash']
                student.save()
        
        elif biometric_type == 'face':
            face_encoding = serializer.validated_data.get('face_encoding', '')
            face_image = serializer.validated_data.get('face_image')
            
            if face_encoding:
                biometric_data['face_encoding'] = face_encoding
            if face_image:
                biometric_data['face_image'] = face_image
            
            # Update student's face_data
            if face_encoding:
                student.face_data = face_encoding
                student.save()
        
        biometric_record = BiometricRecord.objects.create(**biometric_data)
        
        result_serializer = BiometricRecordSerializer(biometric_record)
        return Response({
            'message': f'{biometric_type.title()} enrolled successfully for {student.full_name}',
            'biometric': result_serializer.data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['post'])
    def verify(self, request):
        """
        Verify biometric data and mark attendance
        POST /api/biometrics/verify/
        Body: {
            "biometric_type": "fingerprint",
            "fingerprint_template": "base64_encoded_data",
            "device_info": "Scanner Model X",
            "location": "Main Gate"
        }
        OR
        Body: {
            "biometric_type": "face",
            "face_encoding": "base64_encoded_vector",
            "device_info": "Camera Model Y",
            "location": "Main Gate"
        }
        """
        serializer = BiometricVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        biometric_type = serializer.validated_data['biometric_type']
        device_info = serializer.validated_data.get('device_info', '')
        location = serializer.validated_data.get('location', '')
        
        # In production, implement actual biometric matching algorithm
        # For now, we'll do a simple demonstration
        
        if biometric_type == 'fingerprint':
            fingerprint_template = serializer.validated_data.get('fingerprint_template', '')
            
            if not fingerprint_template:
                return Response(
                    {'error': 'fingerprint_template is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Generate hash for lookup
            fingerprint_hash = hashlib.sha256(fingerprint_template.encode()).hexdigest()
            
            # Find matching biometric record
            try:
                biometric_record = BiometricRecord.objects.get(
                    fingerprint_hash=fingerprint_hash,
                    biometric_type='fingerprint',
                    is_active=True
                )
                
                # Mark as used (creates attendance)
                attendance_record = biometric_record.mark_used()
                
                # Log successful scan
                BiometricScanLog.objects.create(
                    biometric_record=biometric_record,
                    student=biometric_record.student,
                    biometric_type='fingerprint',
                    scanned_by=request.user,
                    confidence_score=95.0,  # In production, use actual confidence score
                    device_info=device_info,
                    location=location,
                    success=True
                )
                
                from gods_eye_backend.attendance.serializers import AttendanceRecordDetailSerializer
                attendance_serializer = AttendanceRecordDetailSerializer(attendance_record)
                
                return Response({
                    'message': f'{biometric_record.student.full_name} verified successfully',
                    'student': {
                        'id': biometric_record.student.id,
                        'name': biometric_record.student.full_name,
                        'admission_number': biometric_record.student.admission_number,
                        'grade': biometric_record.student.grade_and_stream,
                        'photo': biometric_record.student.photo.url if biometric_record.student.photo else None
                    },
                    'attendance': attendance_serializer.data,
                    'confidence_score': 95.0
                }, status=status.HTTP_200_OK)
                
            except BiometricRecord.DoesNotExist:
                # Log failed scan
                BiometricScanLog.objects.create(
                    biometric_type='fingerprint',
                    scanned_by=request.user,
                    device_info=device_info,
                    location=location,
                    success=False,
                    error_message='No matching fingerprint found'
                )
                
                return Response(
                    {'error': 'Fingerprint not recognized'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        elif biometric_type == 'face':
            face_encoding = serializer.validated_data.get('face_encoding', '')
            
            if not face_encoding:
                return Response(
                    {'error': 'face_encoding is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # In production, implement face matching algorithm (e.g., using face_recognition library)
            # For demonstration, we'll return a placeholder response
            
            # Log scan attempt
            BiometricScanLog.objects.create(
                biometric_type='face',
                scanned_by=request.user,
                device_info=device_info,
                location=location,
                success=False,
                error_message='Face recognition matching not yet implemented'
            )
            
            return Response({
                'message': 'Face recognition verification is not yet fully implemented',
                'note': 'In production, implement face matching algorithm here'
            }, status=status.HTTP_501_NOT_IMPLEMENTED)
    
    @action(detail=False, methods=['get'])
    def by_student(self, request):
        """
        Get biometric records for a specific student
        GET /api/biometrics/by_student/?student=1
        """
        student_id = request.query_params.get('student')
        
        if not student_id:
            return Response(
                {'error': 'student parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        biometrics = self.filter_queryset(self.get_queryset()).filter(student_id=student_id)
        serializer = self.get_serializer(biometrics, many=True)
        
        return Response({
            'count': biometrics.count(),
            'biometrics': serializer.data
        }, status=status.HTTP_200_OK)


class BiometricScanLogViewSet(SchoolFilterMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Biometric Scan Logs (read-only)
    """
    queryset = BiometricScanLog.objects.select_related('biometric_record', 'student', 'scanned_by').all()
    serializer_class = BiometricScanLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['biometric_type', 'success', 'student']
    ordering = ['-scanned_at']
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(student__school=user.school)
        
        return queryset.none()