from rest_framework import serializers
from gods_eye_backend.otc.models import OneTimeCode


class OneTimeCodeSerializer(serializers.ModelSerializer):
    """OTC serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_admission = serializers.CharField(source='student.admission_number', read_only=True)
    guardian_name = serializers.CharField(source='guardian.user.get_full_name', read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    is_valid = serializers.BooleanField(read_only=True)
    minutes_until_expiry = serializers.IntegerField(read_only=True)
    used_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = OneTimeCode
        fields = [
            'id', 'student', 'student_name', 'student_admission',
            'guardian', 'guardian_name', 'code', 'is_active',
            'expires_at', 'is_expired', 'is_valid', 'minutes_until_expiry',
            'is_used', 'used_at', 'used_by', 'used_by_name',
            'created_at'
        ]
        read_only_fields = ['id', 'code', 'expires_at', 'is_used', 'used_at', 'used_by', 'created_at']
    
    def get_used_by_name(self, obj):
        if obj.used_by:
            return obj.used_by.get_full_name()
        return None


class OTCGenerateSerializer(serializers.Serializer):
    """Serializer for OTC generation"""
    student = serializers.IntegerField(required=True)


class OTCVerifySerializer(serializers.Serializer):
    """Serializer for OTC verification"""
    code = serializers.CharField(required=True, min_length=6, max_length=6)