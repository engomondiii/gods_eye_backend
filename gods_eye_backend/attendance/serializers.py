from rest_framework import serializers
from gods_eye_backend.attendance.models import AttendanceRecord, AttendanceSummary
from gods_eye_backend.students.serializers import StudentMinimalSerializer
from gods_eye_backend.core.constants import ATTENDANCE_STATUS_CHOICES  # ✅ ADDED THIS IMPORT


class AttendanceRecordSerializer(serializers.ModelSerializer):
    """Basic Attendance Record serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_admission = serializers.CharField(source='student.admission_number', read_only=True)
    student_grade = serializers.CharField(source='student.grade_and_stream', read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    method_display = serializers.CharField(source='get_check_in_method_display', read_only=True)
    marked_by_name = serializers.SerializerMethodField()
    duration_in_school = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'student', 'student_name', 'student_admission', 'student_grade',
            'school', 'school_name', 'date', 'check_in_time', 'check_out_time',
            'status', 'status_display', 'check_in_method', 'method_display',
            'is_late', 'minutes_late', 'marked_by', 'marked_by_name',
            'notes', 'academic_year', 'term', 'duration_in_school',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_marked_by_name(self, obj):
        if obj.marked_by:
            return obj.marked_by.get_full_name()
        return None


class AttendanceRecordDetailSerializer(serializers.ModelSerializer):
    """Detailed Attendance Record serializer with student data"""
    student_data = StudentMinimalSerializer(source='student', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    method_display = serializers.CharField(source='get_check_in_method_display', read_only=True)
    marked_by_name = serializers.SerializerMethodField()
    marked_by_email = serializers.SerializerMethodField()
    duration_in_school = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'student', 'student_data', 'school', 'date',
            'check_in_time', 'check_out_time', 'status', 'status_display',
            'check_in_method', 'method_display', 'is_late', 'minutes_late',
            'marked_by', 'marked_by_name', 'marked_by_email', 'notes',
            'academic_year', 'term', 'duration_in_school',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_marked_by_name(self, obj):
        if obj.marked_by:
            return obj.marked_by.get_full_name()
        return None
    
    def get_marked_by_email(self, obj):
        if obj.marked_by:
            return obj.marked_by.email
        return None


class AttendanceMarkSerializer(serializers.Serializer):
    """Serializer for manually marking attendance"""
    student = serializers.IntegerField(required=True)
    date = serializers.DateField(required=True)
    status = serializers.ChoiceField(choices=ATTENDANCE_STATUS_CHOICES, required=True)
    check_in_time = serializers.DateTimeField(required=False, allow_null=True)
    notes = serializers.CharField(required=False, allow_blank=True)


class BulkAttendanceMarkSerializer(serializers.Serializer):
    """Serializer for bulk marking attendance"""
    date = serializers.DateField(required=True)
    students = serializers.ListField(
        child=serializers.DictField(),
        required=True
    )


class AttendanceSummarySerializer(serializers.ModelSerializer):
    """Attendance Summary serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_admission = serializers.CharField(source='student.admission_number', read_only=True)
    
    class Meta:
        model = AttendanceSummary
        fields = [
            'id', 'student', 'student_name', 'student_admission',
            'academic_year', 'term', 'total_days', 'present_days',
            'absent_days', 'late_days', 'excused_days',
            'attendance_percentage', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AttendanceStatisticsSerializer(serializers.Serializer):
    """Serializer for attendance statistics"""
    date = serializers.DateField()
    total_students = serializers.IntegerField()
    present = serializers.IntegerField()
    absent = serializers.IntegerField()
    late = serializers.IntegerField()
    excused = serializers.IntegerField()
    attendance_rate = serializers.FloatField()
    late_rate = serializers.FloatField()