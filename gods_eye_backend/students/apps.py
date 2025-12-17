from django.apps import AppConfig


class StudentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.students'
    label = 'students'
    verbose_name = 'Students Management'
    
    def ready(self):
        """Import signals when app is ready"""
        pass  # Import signals here if needed in the future