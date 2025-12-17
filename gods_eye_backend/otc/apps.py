from django.apps import AppConfig


class OtcConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.otc'
    label = 'otc'
    verbose_name = 'One-Time Code Attendance'