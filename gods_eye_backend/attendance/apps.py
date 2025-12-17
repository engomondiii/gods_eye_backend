from django.apps import AppConfig


class AttendanceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.attendance'
    label = 'attendance'
    verbose_name = 'Attendance Management'
    
    def ready(self):
        import gods_eye_backend.attendance.signals