from rest_framework import serializers
from gods_eye_backend.notifications.models import Notification, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    """Notification serializer"""
    notification_type_display = serializers.CharField(
        source='get_notification_type_display',
        read_only=True
    )
    recipient_name = serializers.CharField(
        source='recipient.get_full_name',
        read_only=True
    )
    student_name = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = [
            'id',
            'recipient',
            'recipient_name',
            'title',
            'message',
            'notification_type',
            'notification_type_display',
            'send_email',
            'send_sms',
            'send_push',
            'in_app',
            'is_read',
            'read_at',
            'email_sent',
            'email_sent_at',
            'sms_sent',
            'sms_sent_at',
            'push_sent',
            'push_sent_at',
            'student',
            'student_name',
            'payment_request',
            'attendance_record',
            'data',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'email_sent',
            'email_sent_at',
            'sms_sent',
            'sms_sent_at',
            'push_sent',
            'push_sent_at',
            'created_at',
        ]

    def get_student_name(self, obj):
        if obj.student:
            return obj.student.full_name
        return None


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    """Notification Preference serializer"""
    user_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )

    class Meta:
        model = NotificationPreference
        fields = [
            'id',
            'user',
            'user_name',
            'attendance_email',
            'attendance_sms',
            'attendance_push',
            'payment_email',
            'payment_sms',
            'payment_push',
            'general_email',
            'general_sms',
            'general_push',
            'academic_email',
            'academic_sms',
            'academic_push',
            'emergency_email',
            'emergency_sms',
            'emergency_push',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]


class SendNotificationSerializer(serializers.Serializer):
    """Serializer for sending custom notifications"""
    recipients = serializers.ListField(
        child=serializers.IntegerField(),
        required=True
    )
    title = serializers.CharField(
        required=True,
        max_length=200
    )
    message = serializers.CharField(
        required=True,
        style={"base_template": "textarea.html"}
    )
    notification_type = serializers.ChoiceField(
        choices=[
            'attendance',
            'payment',
            'general',
            'emergency',
            'academic',
        ],
        required=True
    )
    send_email = serializers.BooleanField(default=False)
    send_sms = serializers.BooleanField(default=False)
    send_push = serializers.BooleanField(default=False)
