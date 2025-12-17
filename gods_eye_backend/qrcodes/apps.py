from django.apps import AppConfig


class QrcodesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.qrcodes'
    label = 'qrcodes'
    verbose_name = 'QR Code Attendance'