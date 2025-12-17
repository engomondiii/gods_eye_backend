from rest_framework import serializers
from gods_eye_backend.qrcodes.models import QRCode, QRCodeScanLog


class QRCodeSerializer(serializers.ModelSerializer):
    """QR Code serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_admission = serializers.CharField(source='student.admission_number', read_only=True)
    student_photo = serializers.ImageField(source='student.photo', read_only=True)
    
    class Meta:
        model = QRCode
        fields = [
            'id', 'student', 'student_name', 'student_admission', 
            'student_photo', 'code', 'is_active', 'generated_at',
            'last_scanned', 'scan_count', 'created_at'
        ]
        read_only_fields = ['id', 'code', 'generated_at', 'last_scanned', 'scan_count', 'created_at']


class QRCodeScanSerializer(serializers.Serializer):
    """Serializer for QR code scanning"""
    code = serializers.CharField(required=True)
    location = serializers.CharField(required=False, allow_blank=True)
    device_info = serializers.CharField(required=False, allow_blank=True)


class QRCodeScanLogSerializer(serializers.ModelSerializer):
    """QR Code Scan Log serializer"""
    student_name = serializers.CharField(source='qr_code.student.full_name', read_only=True)
    scanned_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = QRCodeScanLog
        fields = [
            'id', 'qr_code', 'student_name', 'scanned_at', 
            'scanned_by', 'scanned_by_name', 'location', 
            'device_info', 'success', 'error_message', 'created_at'
        ]
        read_only_fields = ['id', 'scanned_at', 'created_at']
    
    def get_scanned_by_name(self, obj):
        if obj.scanned_by:
            return obj.scanned_by.get_full_name()
        return None