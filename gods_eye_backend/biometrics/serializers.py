from rest_framework import serializers
from gods_eye_backend.biometrics.models import BiometricRecord, BiometricScanLog


class BiometricRecordSerializer(serializers.ModelSerializer):
    """Biometric Record serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_admission = serializers.CharField(source='student.admission_number', read_only=True)
    biometric_type_display = serializers.CharField(source='get_biometric_type_display', read_only=True)
    enrolled_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = BiometricRecord
        fields = [
            'id', 'student', 'student_name', 'student_admission',
            'biometric_type', 'biometric_type_display', 'is_active',
            'enrolled_at', 'enrolled_by', 'enrolled_by_name',
            'last_used', 'use_count', 'face_image', 'created_at'
        ]
        read_only_fields = ['id', 'enrolled_at', 'last_used', 'use_count', 'created_at']
    
    def get_enrolled_by_name(self, obj):
        if obj.enrolled_by:
            return obj.enrolled_by.get_full_name()
        return None


class BiometricEnrollSerializer(serializers.Serializer):
    """Serializer for biometric enrollment"""
    student = serializers.IntegerField(required=True)
    biometric_type = serializers.ChoiceField(
        choices=['fingerprint', 'face'],
        required=True
    )
    fingerprint_template = serializers.CharField(required=False, allow_blank=True)
    face_encoding = serializers.CharField(required=False, allow_blank=True)
    face_image = serializers.ImageField(required=False, allow_null=True)


class BiometricVerifySerializer(serializers.Serializer):
    """Serializer for biometric verification"""
    biometric_type = serializers.ChoiceField(
        choices=['fingerprint', 'face'],
        required=True
    )
    fingerprint_template = serializers.CharField(required=False, allow_blank=True)
    face_encoding = serializers.CharField(required=False, allow_blank=True)
    device_info = serializers.CharField(required=False, allow_blank=True)
    location = serializers.CharField(required=False, allow_blank=True)


class BiometricScanLogSerializer(serializers.ModelSerializer):
    """Biometric Scan Log serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    scanned_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = BiometricScanLog
        fields = [
            'id', 'biometric_record', 'student', 'student_name',
            'biometric_type', 'scanned_at', 'scanned_by', 'scanned_by_name',
            'confidence_score', 'device_info', 'location',
            'success', 'error_message', 'created_at'
        ]
        read_only_fields = ['id', 'scanned_at', 'created_at']
    
    def get_scanned_by_name(self, obj):
        if obj.scanned_by:
            return obj.scanned_by.get_full_name()
        return None