from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from gods_eye_backend.notifications.models import Notification, NotificationPreference
from gods_eye_backend.notifications.serializers import (
    NotificationSerializer,
    NotificationPreferenceSerializer,
    SendNotificationSerializer
)
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher


class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Notification operations
    
    Endpoints:
    - GET /api/notifications/ - List notifications
    - POST /api/notifications/ - Create notification (admin only)
    - GET /api/notifications/{id}/ - Get notification details
    - PATCH /api/notifications/{id}/ - Update notification
    - DELETE /api/notifications/{id}/ - Delete notification
    - GET /api/notifications/my_notifications/ - Get user's notifications
    - POST /api/notifications/{id}/mark_read/ - Mark as read
    - POST /api/notifications/mark_all_read/ - Mark all as read
    - GET /api/notifications/unread_count/ - Get unread count
    - POST /api/notifications/send_notification/ - Send custom notification
    """
    queryset = Notification.objects.select_related('recipient', 'student').all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['notification_type', 'is_read', 'student']
    ordering = ['-created_at']
    
    def get_permissions(self):
        """Only admins can send custom notifications"""
        if self.action in ['create', 'send_notification']:
            return [IsSuperAdmin() | IsSchoolAdmin() | IsTeacher()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Users see only their own notifications"""
        user = self.request.user
        
        if user.is_superadmin:
            return self.queryset
        
        # Users see their own notifications
        return self.queryset.filter(recipient=user)
    
    @action(detail=False, methods=['get'])
    def my_notifications(self, request):
        """
        Get current user's notifications
        GET /api/notifications/my_notifications/
        """
        notifications = self.filter_queryset(
            self.get_queryset().filter(recipient=request.user)
        )
        
        # Paginate
        page = self.paginate_queryset(notifications)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(notifications, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """
        Mark notification as read
        POST /api/notifications/{id}/mark_read/
        """
        notification = self.get_object()
        notification.mark_as_read()
        
        serializer = self.get_serializer(notification)
        return Response({
            'message': 'Notification marked as read',
            'notification': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """
        Mark all notifications as read
        POST /api/notifications/mark_all_read/
        """
        from django.utils import timezone
        
        updated = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(
            is_read=True,
            read_at=timezone.now()
        )
        
        return Response({
            'message': f'{updated} notification(s) marked as read',
            'count': updated
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """
        Get unread notification count
        GET /api/notifications/unread_count/
        """
        count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
        
        return Response({
            'unread_count': count
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def send_notification(self, request):
        """
        Send custom notification to multiple recipients
        POST /api/notifications/send_notification/
        Body: {
            "recipients": [1, 2, 3],
            "title": "Important Notice",
            "message": "School will be closed tomorrow",
            "notification_type": "general",
            "send_email": true,
            "send_sms": false,
            "send_push": true
        }
        """
        from gods_eye_backend.notifications.utils import send_custom_notification
        
        serializer = SendNotificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        recipient_ids = serializer.validated_data['recipients']
        title = serializer.validated_data['title']
        message = serializer.validated_data['message']
        notification_type = serializer.validated_data['notification_type']
        send_email = serializer.validated_data['send_email']
        send_sms = serializer.validated_data['send_sms']
        send_push = serializer.validated_data['send_push']
        
        from gods_eye_backend.authentication.models import CustomUser
        recipients = CustomUser.objects.filter(id__in=recipient_ids)
        
        sent_count = 0
        notifications = []
        
        for recipient in recipients:
            notification = send_custom_notification(
                recipient=recipient,
                title=title,
                message=message,
                notification_type=notification_type,
                send_email=send_email,
                send_sms=send_sms,
                send_push=send_push
            )
            notifications.append(notification)
            sent_count += 1
        
        result_serializer = NotificationSerializer(notifications, many=True)
        
        return Response({
            'message': f'Sent {sent_count} notification(s)',
            'count': sent_count,
            'notifications': result_serializer.data
        }, status=status.HTTP_201_CREATED)


class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Notification Preference operations
    """
    queryset = NotificationPreference.objects.all()
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Users see only their own preferences"""
        user = self.request.user
        
        if user.is_superadmin:
            return self.queryset
        
        return self.queryset.filter(user=user)
    
    @action(detail=False, methods=['get'])
    def my_preferences(self, request):
        """
        Get current user's notification preferences
        GET /api/notifications/preferences/my_preferences/
        """
        preferences, created = NotificationPreference.objects.get_or_create(
            user=request.user
        )
        
        serializer = self.get_serializer(preferences)
        return Response(serializer.data)
    
    @action(detail=False, methods=['patch'])
    def update_preferences(self, request):
        """
        Update current user's notification preferences
        PATCH /api/notifications/preferences/update_preferences/
        """
        preferences, created = NotificationPreference.objects.get_or_create(
            user=request.user
        )
        
        serializer = self.get_serializer(
            preferences,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'message': 'Preferences updated successfully',
            'preferences': serializer.data
        }, status=status.HTTP_200_OK)