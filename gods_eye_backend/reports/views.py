from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import HttpResponse
from datetime import datetime, date
import time
import json
from gods_eye_backend.reports.models import Report, ScheduledReport
from gods_eye_backend.reports.serializers import (
    ReportSerializer,
    GenerateReportSerializer,
    ScheduledReportSerializer
)
from gods_eye_backend.reports.utils import (
    generate_attendance_report_data,
    generate_payment_report_data,
    generate_student_report_data,
    generate_comprehensive_report_data
)
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher
from gods_eye_backend.core.mixins import SchoolFilterMixin


class ReportViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Report operations
    
    Endpoints:
    - GET /api/reports/ - List reports
    - POST /api/reports/ - Generate report
    - GET /api/reports/{id}/ - Get report details
    - DELETE /api/reports/{id}/ - Delete report
    - POST /api/reports/generate/ - Generate new report
    - GET /api/reports/download/{id}/ - Download report file
    """
    queryset = Report.objects.select_related('school', 'generated_by').all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['school', 'report_type', 'report_format']
    ordering = ['-created_at']
    
    def get_permissions(self):
        """Only school staff can generate reports"""
        if self.action in ['create', 'generate']:
            return [IsSuperAdmin() | IsSchoolAdmin() | IsTeacher()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """
        Generate a new report
        POST /api/reports/generate/
        Body: {
            "report_type": "attendance",
            "title": "Monthly Attendance Report",
            "start_date": "2025-01-01",
            "end_date": "2025-01-31",
            "report_format": "pdf",
            "filters": {"grade": "grade_5"}
        }
        """
        serializer = GenerateReportSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        report_type = serializer.validated_data['report_type']
        title = serializer.validated_data['title']
        description = serializer.validated_data.get('description', '')
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']
        report_format = serializer.validated_data['report_format']
        filters = serializer.validated_data.get('filters', {})
        
        # Get school
        if request.user.is_superadmin:
            school_id = request.data.get('school')
            if not school_id:
                return Response(
                    {'error': 'school parameter is required for super admin'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            from gods_eye_backend.schools.models import School
            school = School.objects.get(id=school_id)
        else:
            school = request.user.school
        
        # Start timer
        start_time = time.time()
        
        # Generate report data based on type
        if report_type == 'attendance':
            data = generate_attendance_report_data(school, start_date, end_date, filters)
        elif report_type == 'payment':
            data = generate_payment_report_data(school, start_date, end_date, filters)
        elif report_type == 'comprehensive':
            data = generate_comprehensive_report_data(school, start_date, end_date)
        elif report_type == 'student':
            student_id = filters.get('student_id')
            if not student_id:
                return Response(
                    {'error': 'student_id is required in filters for student report'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            from gods_eye_backend.students.models import Student
            student = Student.objects.get(id=student_id)
            data = generate_student_report_data(student, start_date, end_date)
        else:
            data = {'message': 'Report type not yet implemented'}
        
        # Calculate generation time
        generation_time = time.time() - start_time
        
        # Create report record
        report = Report.objects.create(
            school=school,
            generated_by=request.user,
            report_type=report_type,
            title=title,
            description=description,
            start_date=start_date,
            end_date=end_date,
            report_format=report_format,
            filters=filters,
            generation_time=generation_time
        )
        
        # Return data based on format
        if report_format == 'json':
            return Response({
                'message': 'Report generated successfully',
                'report_id': report.id,
                'generation_time': round(generation_time, 2),
                'data': data
            }, status=status.HTTP_200_OK)
        
        elif report_format == 'csv':
            # Generate CSV
            import csv
            from io import StringIO
            
            output = StringIO()
            writer = csv.writer(output)
            
            # Write CSV content based on report type
            if report_type == 'attendance':
                writer.writerow(['Date', 'Total', 'Present', 'Absent', 'Late', 'Rate (%)'])
                for date_str, date_data in data['by_date'].items():
                    writer.writerow([
                        date_str,
                        date_data['total'],
                        date_data['present'],
                        date_data['absent'],
                        date_data['late'],
                        date_data['rate']
                    ])
            
            response = HttpResponse(output.getvalue(), content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="{title}.csv"'
            return response
        
        else:
            # For PDF and Excel, return JSON data for now
            # TODO: Implement PDF and Excel generation
            return Response({
                'message': f'{report_format.upper()} generation not yet implemented. Returning JSON data.',
                'report_id': report.id,
                'generation_time': round(generation_time, 2),
                'data': data,
                'note': 'Implement PDF/Excel generation using libraries like ReportLab or openpyxl'
            }, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """
        Download report file
        GET /api/reports/{id}/download/
        """
        report = self.get_object()
        
        if report.file:
            response = HttpResponse(report.file, content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{report.title}.{report.report_format}"'
            return response
        
        return Response(
            {'error': 'Report file not found'},
            status=status.HTTP_404_NOT_FOUND
        )


class ScheduledReportViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Scheduled Report operations
    """
    queryset = ScheduledReport.objects.select_related('school', 'created_by').all()
    serializer_class = ScheduledReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['school', 'report_type', 'frequency', 'is_active']
    ordering = ['-created_at']
    
    def get_permissions(self):
        """Only school admins can manage scheduled reports"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSuperAdmin() | IsSchoolAdmin()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    def perform_create(self, serializer):
        """Set created_by on creation"""
        serializer.save(created_by=self.request.user)