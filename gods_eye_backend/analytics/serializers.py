from rest_framework import serializers
from gods_eye_backend.analytics.models import (
    DailyAnalytics,
    WeeklyAnalytics,
    MonthlyAnalytics
)


class DailyAnalyticsSerializer(serializers.ModelSerializer):
    """Daily Analytics serializer"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = DailyAnalytics
        fields = [
            'id', 'school', 'school_name', 'date',
            'total_students', 'active_students', 'new_students',
            'attendance_records', 'present_count', 'absent_count',
            'late_count', 'attendance_rate', 'payment_requests_created',
            'payments_received', 'total_collected', 'total_guardians',
            'active_guardians', 'total_teachers', 'active_teachers',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class WeeklyAnalyticsSerializer(serializers.ModelSerializer):
    """Weekly Analytics serializer"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = WeeklyAnalytics
        fields = [
            'id', 'school', 'school_name', 'week_start', 'week_end',
            'year', 'week_number', 'avg_attendance_rate',
            'total_present', 'total_absent', 'total_late',
            'total_collected', 'payment_requests_count',
            'payments_count', 'collection_rate', 'qr_scans',
            'biometric_scans', 'otc_used', 'manual_entries',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class MonthlyAnalyticsSerializer(serializers.ModelSerializer):
    """Monthly Analytics serializer"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = MonthlyAnalytics
        fields = [
            'id', 'school', 'school_name', 'year', 'month', 'month_name',
            'total_students', 'new_students', 'students_with_guardians',
            'avg_attendance_rate', 'total_school_days', 'total_present',
            'total_absent', 'total_late', 'total_expected',
            'total_collected', 'total_outstanding', 'collection_rate',
            'notifications_sent', 'emails_sent', 'sms_sent',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class DashboardMetricsSerializer(serializers.Serializer):
    """Dashboard metrics serializer"""
    # Current metrics
    total_students = serializers.IntegerField()
    total_teachers = serializers.IntegerField()
    total_guardians = serializers.IntegerField()
    
    # Today's attendance
    today_attendance_rate = serializers.FloatField()
    today_present = serializers.IntegerField()
    today_absent = serializers.IntegerField()
    today_late = serializers.IntegerField()
    
    # This week
    week_attendance_rate = serializers.FloatField()
    week_collected = serializers.DecimalField(max_digits=12, decimal_places=2)
    
    # This month
    month_attendance_rate = serializers.FloatField()
    month_collected = serializers.DecimalField(max_digits=12, decimal_places=2)
    month_outstanding = serializers.DecimalField(max_digits=12, decimal_places=2)
    
    # Trends
    attendance_trend = serializers.ListField(child=serializers.DictField())
    payment_trend = serializers.ListField(child=serializers.DictField())


class AttendanceTrendSerializer(serializers.Serializer):
    """Attendance trend serializer"""
    date = serializers.DateField()
    total = serializers.IntegerField()
    present = serializers.IntegerField()
    absent = serializers.IntegerField()
    late = serializers.IntegerField()
    rate = serializers.FloatField()


class PaymentTrendSerializer(serializers.Serializer):
    """Payment trend serializer"""
    date = serializers.DateField()
    collected = serializers.DecimalField(max_digits=12, decimal_places=2)
    count = serializers.IntegerField()


class ComparativeAnalyticsSerializer(serializers.Serializer):
    """Comparative analytics serializer"""
    current_period = serializers.DictField()
    previous_period = serializers.DictField()
    comparison = serializers.DictField()