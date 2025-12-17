from rest_framework import serializers
from gods_eye_backend.reports.models import Report, ScheduledReport


class ReportSerializer(serializers.ModelSerializer):
    """Report serializer"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    generated_by_name = serializers.CharField(source='generated_by.get_full_name', read_only=True)
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    report_format_display = serializers.CharField(source='get_report_format_display', read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id', 'school', 'school_name', 'generated_by', 'generated_by_name',
            'report_type', 'report_type_display', 'title', 'description',
            'start_date', 'end_date', 'report_format', 'report_format_display',
            'file', 'file_url', 'filters', 'file_size', 'generation_time',
            'created_at'
        ]
        read_only_fields = ['id', 'file_size', 'generation_time', 'created_at']
    
    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return None


class GenerateReportSerializer(serializers.Serializer):
    """Serializer for generating reports"""
    report_type = serializers.ChoiceField(
        choices=['attendance', 'payment', 'student', 'academic', 'comprehensive'],
        required=True
    )
    title = serializers.CharField(required=True, max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    start_date = serializers.DateField(required=True)
    end_date = serializers.DateField(required=True)
    report_format = serializers.ChoiceField(
        choices=['pdf', 'excel', 'csv', 'json'],
        default='pdf'
    )
    filters = serializers.JSONField(required=False)
    
    def validate(self, data):
        """Validate date range"""
        if data['end_date'] < data['start_date']:
            raise serializers.ValidationError({
                'end_date': 'End date must be after start date'
            })
        return data


class ScheduledReportSerializer(serializers.ModelSerializer):
    """Scheduled Report serializer"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    frequency_display = serializers.CharField(source='get_frequency_display', read_only=True)
    recipient_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ScheduledReport
        fields = [
            'id', 'school', 'school_name', 'created_by', 'created_by_name',
            'name', 'report_type', 'report_type_display', 'frequency',
            'frequency_display', 'recipients', 'recipient_count',
            'report_format', 'filters', 'is_active', 'last_run',
            'next_run', 'created_at'
        ]
        read_only_fields = ['id', 'last_run', 'next_run', 'created_at']
    
    def get_recipient_count(self, obj):
        return obj.recipients.count()