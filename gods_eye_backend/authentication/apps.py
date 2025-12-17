from django.apps import AppConfig


class AuthenticationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.authentication'
    label = 'authentication'
    verbose_name = 'Authentication & Users'