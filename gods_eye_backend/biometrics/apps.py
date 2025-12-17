from django.apps import AppConfig


class BiometricsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.biometrics'
    label = 'biometrics'
    verbose_name = 'Biometric Attendance'