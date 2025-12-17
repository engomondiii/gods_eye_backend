from django.apps import AppConfig


class TeachersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.teachers'
    label = 'teachers'
    verbose_name = 'Teachers Management'