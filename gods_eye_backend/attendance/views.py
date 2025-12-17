from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Count, Q, Avg
from datetime import datetime, date, timedelta
from gods_eye_backend.attendance.models import AttendanceRecord, AttendanceSummary
from gods_eye_backend.attendance.serializers import (
    AttendanceRecordSerializer,
    AttendanceRecordDetailSerializer,
    AttendanceMarkSerializer,
    BulkAttendanceMarkSerializer,
    AttendanceSummarySerializer,
    AttendanceStatisticsSerializer
)
from gods_eye_backend.students.models import Student
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher, IsGuardian
from gods_eye_backend.core.mixins import SchoolFilterMixin


class AttendanceRecordViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Attendance Record operations
    
    Endpoints:
    - GET /api/attendance/ - List attendance records
    - POST /api/attendance/ - Create attendance record
    - GET /api/attendance/{id}/ - Get attendance details
    - PUT/PATCH /api/attendance/{id}/ - Update attendance
    - DELETE /api/attendance/{id}/ - Delete attendance
    - POST /api/attendance/mark_present/ - Mark student present
    - POST /api/attendance/mark_absent/ - Mark student absent
    - POST /api/attendance/bulk_mark/ - Bulk mark attendance
    - GET /api/attendance/today/ - Today's attendance
    - GET /api/attendance/by_date/?date=YYYY-MM-DD - Attendance by date
    - GET /api/attendance/by_student/?student=ID - Student's attendance history
    - GET /api/attendance/statistics/?date=YYYY-MM-DD - Daily statistics
    - GET /api/attendance/absent_students/?date=YYYY-MM-DD - List absent students
    """
    queryset = AttendanceRecord.objects.select_related('student', 'school', 'marked_by').all()
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['student', 'school', 'date', 'status', 'check_in_method', 'academic_year', 'term']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']
    ordering_fields = ['date', 'check_in_time', 'created_at']
    ordering = ['-date', '-check_in_time']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AttendanceRecordDetailSerializer
        return AttendanceRecordSerializer
    
    def get_permissions(self):
        """
        Super Admin: Full CRUD
        School Admin: CRUD for their school
        Teachers: CRUD for their school
        Guardians: Read only their students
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
            # Guardians see only their students' attendance
            return queryset.filter(student__guardian_links__guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['post'])
    def mark_present(self, request):
        """
        Mark a student as present
        POST /api/attendance/mark_present/
        Body: {"student": 1, "date": "2025-01-15", "check_in_time": "2025-01-15T08:00:00Z"}
        """
        serializer = AttendanceMarkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        student_id = serializer.validated_data['student']
        date = serializer.validated_data['date']
        check_in_time = serializer.validated_data.get('check_in_time', timezone.now())
        
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get or create attendance record
        record, created = AttendanceRecord.objects.get_or_create(
            student=student,
            date=date,
            defaults={
                'school': student.school,
                'academic_year': student.school.settings.academic_year,
                'term': student.school.settings.current_term
            }
        )
        
        # Mark present
        record.mark_present(
            check_in_time=check_in_time,
            method='manual',
            marked_by=request.user
        )
        
        serializer = AttendanceRecordDetailSerializer(record)
        return Response({
            'message': f'{student.full_name} marked as present',
            'attendance': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def mark_absent(self, request):
        """
        Mark a student as absent
        POST /api/attendance/mark_absent/
        Body: {"student": 1, "date": "2025-01-15", "notes": "Sick"}
        """
        serializer = AttendanceMarkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        student_id = serializer.validated_data['student']
        date = serializer.validated_data['date']
        notes = serializer.validated_data.get('notes', '')
        
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get or create attendance record
        record, created = AttendanceRecord.objects.get_or_create(
            student=student,
            date=date,
            defaults={
                'school': student.school,
                'academic_year': student.school.settings.academic_year,
                'term': student.school.settings.current_term
            }
        )
        
        # Mark absent
        record.mark_absent(reason=notes, marked_by=request.user)
        
        serializer = AttendanceRecordDetailSerializer(record)
        return Response({
            'message': f'{student.full_name} marked as absent',
            'attendance': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def bulk_mark(self, request):
        """
        Bulk mark attendance for multiple students
        POST /api/attendance/bulk_mark/
        Body: {
            "date": "2025-01-15",
            "students": [
                {"student": 1, "status": "present"},
                {"student": 2, "status": "absent", "notes": "Sick"},
                {"student": 3, "status": "late"}
            ]
        }
        """
        serializer = BulkAttendanceMarkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        date = serializer.validated_data['date']
        students_data = serializer.validated_data['students']
        
        created_count = 0
        updated_count = 0
        results = []
        
        for data in students_data:
            try:
                student = Student.objects.get(id=data['student'])
            except Student.DoesNotExist:
                results.append({
                    'student': data['student'],
                    'error': 'Student not found'
                })
                continue
            
            # Get or create attendance record
            record, created = AttendanceRecord.objects.get_or_create(
                student=student,
                date=date,
                defaults={
                    'school': student.school,
                    'status': data['status'],
                    'marked_by': request.user,
                    'check_in_method': 'manual',
                    'notes': data.get('notes', ''),
                    'academic_year': student.school.settings.academic_year,
                    'term': student.school.settings.current_term
                }
            )
            
            if not created:
                # Update existing record
                record.status = data['status']
                record.notes = data.get('notes', '')
                record.marked_by = request.user
                record.save()
                updated_count += 1
            else:
                created_count += 1
            
            results.append({
                'student': student.id,
                'name': student.full_name,
                'status': data['status'],
                'action': 'created' if created else 'updated'
            })
        
        return Response({
            'message': f'Bulk attendance marked: {created_count} created, {updated_count} updated',
            'created': created_count,
            'updated': updated_count,
            'results': results
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """
        Get today's attendance records
        GET /api/attendance/today/
        """
        today = date.today()
        queryset = self.filter_queryset(self.get_queryset())
        records = queryset.filter(date=today)
        
        serializer = self.get_serializer(records, many=True)
        
        # Calculate statistics
        total = records.count()
        present = records.filter(status='present').count()
        absent = records.filter(status='absent').count()
        late = records.filter(status='late').count()
        
        return Response({
            'date': today,
            'total': total,
            'present': present,
            'absent': absent,
            'late': late,
            'records': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def by_date(self, request):
        """
        Get attendance by specific date
        GET /api/attendance/by_date/?date=2025-01-15
        """
        date_str = request.query_params.get('date')
        
        if not date_str:
            return Response(
                {'error': 'date parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        records = queryset.filter(date=date_obj)
        
        serializer = self.get_serializer(records, many=True)
        
        return Response({
            'date': date_obj,
            'count': records.count(),
            'records': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def by_student(self, request):
        """
        Get attendance history for a specific student
        GET /api/attendance/by_student/?student=1&start_date=2025-01-01&end_date=2025-01-31
        """
        student_id = request.query_params.get('student')
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        if not student_id:
            return Response(
                {'error': 'student parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        records = queryset.filter(student_id=student_id)
        
        # Apply date filters if provided
        if start_date:
            try:
                start = datetime.strptime(start_date, '%Y-%m-%d').date()
                records = records.filter(date__gte=start)
            except ValueError:
                pass
        
        if end_date:
            try:
                end = datetime.strptime(end_date, '%Y-%m-%d').date()
                records = records.filter(date__lte=end)
            except ValueError:
                pass
        
        records = records.order_by('-date')
        
        serializer = self.get_serializer(records, many=True)
        
        # Calculate statistics
        total = records.count()
        present = records.filter(status='present').count()
        absent = records.filter(status='absent').count()
        late = records.filter(status='late').count()
        
        attendance_rate = (present / total * 100) if total > 0 else 0
        
        return Response({
            'student_id': student_id,
            'total_days': total,
            'present': present,
            'absent': absent,
            'late': late,
            'attendance_rate': round(attendance_rate, 2),
            'records': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get attendance statistics for a specific date
        GET /api/attendance/statistics/?date=2025-01-15
        """
        date_str = request.query_params.get('date', str(date.today()))
        
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        records = queryset.filter(date=date_obj)
        
        total = records.count()
        present = records.filter(status='present').count()
        absent = records.filter(status='absent').count()
        late = records.filter(status='late').count()
        excused = records.filter(status='excused').count()
        
        attendance_rate = (present / total * 100) if total > 0 else 0
        late_rate = (late / total * 100) if total > 0 else 0
        
        data = {
            'date': date_obj,
            'total_students': total,
            'present': present,
            'absent': absent,
            'late': late,
            'excused': excused,
            'attendance_rate': round(attendance_rate, 2),
            'late_rate': round(late_rate, 2)
        }
        
        serializer = AttendanceStatisticsSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def absent_students(self, request):
        """
        Get list of absent students for a specific date
        GET /api/attendance/absent_students/?date=2025-01-15
        """
        date_str = request.query_params.get('date', str(date.today()))
        
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        absent_records = queryset.filter(date=date_obj, status='absent')
        
        serializer = self.get_serializer(absent_records, many=True)
        
        return Response({
            'date': date_obj,
            'count': absent_records.count(),
            'absent_students': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def late_students(self, request):
        """
        Get list of late students for a specific date
        GET /api/attendance/late_students/?date=2025-01-15
        """
        date_str = request.query_params.get('date', str(date.today()))
        
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        late_records = queryset.filter(date=date_obj, is_late=True)
        
        serializer = self.get_serializer(late_records, many=True)
        
        return Response({
            'date': date_obj,
            'count': late_records.count(),
            'late_students': serializer.data
        }, status=status.HTTP_200_OK)


class AttendanceSummaryViewSet(SchoolFilterMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Attendance Summary (read-only)
    """
    queryset = AttendanceSummary.objects.select_related('student').all()
    serializer_class = AttendanceSummarySerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['student', 'academic_year', 'term']
    ordering = ['-academic_year', '-term']
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            return queryset.filter(student__guardian_links__guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(student__school=user.school)
        
        return queryset.none()