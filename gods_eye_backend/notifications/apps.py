from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.notifications'
    label = 'notifications'
    verbose_name = 'Notifications Management'