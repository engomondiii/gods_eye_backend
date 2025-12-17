from rest_framework import serializers
from gods_eye_backend.schools.models import School, SchoolSettings
from gods_eye_backend.locations.serializers import CountySerializer


class SchoolSettingsSerializer(serializers.ModelSerializer):
    """School Settings serializer"""
    class Meta:
        model = SchoolSettings
        fields = [
            'school', 'enable_biometric', 'enable_qr_code', 'enable_otc',
            'auto_mark_absent', 'attendance_grace_period', 'school_start_time',
            'require_payment_approval', 'auto_send_reminders', 'reminder_days_before',
            'enable_sms', 'enable_email', 'enable_push_notifications',
            'current_term', 'academic_year', 'created_at', 'updated_at'
        ]
        read_only_fields = ['school', 'created_at', 'updated_at']


class SchoolSerializer(serializers.ModelSerializer):
    """Basic School serializer"""
    county_name = serializers.CharField(source='county.name', read_only=True)
    approval_status_display = serializers.CharField(source='get_approval_status_display', read_only=True)
    
    class Meta:
        model = School
        fields = [
            'id', 'name', 'nemis_code', 'phone', 'email', 'address',
            'county', 'county_name', 'approval_status', 'approval_status_display',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'approval_status', 'created_at', 'updated_at']


class SchoolDetailSerializer(serializers.ModelSerializer):
    """Detailed School serializer with settings and county data"""
    county_data = CountySerializer(source='county', read_only=True)
    settings = SchoolSettingsSerializer(read_only=True)
    approval_status_display = serializers.CharField(source='get_approval_status_display', read_only=True)
    approved_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = School
        fields = [
            'id', 'name', 'nemis_code', 'phone', 'email', 'address',
            'county', 'county_data', 'approval_status', 'approval_status_display',
            'approved_by', 'approved_by_name', 'approved_at', 'rejection_reason',
            'is_active', 'settings', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'approval_status', 'approved_by', 'approved_at', 'created_at', 'updated_at']
    
    def get_approved_by_name(self, obj):
        """Get name of approver"""
        if obj.approved_by:
            return obj.approved_by.get_full_name()
        return None


class SchoolApprovalSerializer(serializers.Serializer):
    """Serializer for school approval/rejection"""
    rejection_reason = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Reason for rejection (required if rejecting)"
    )