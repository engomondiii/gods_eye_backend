from django.apps import AppConfig


class SchoolsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.schools'
    label = 'schools'
    verbose_name = 'Schools Management'
    
    def ready(self):
        import gods_eye_backend.schools.signals