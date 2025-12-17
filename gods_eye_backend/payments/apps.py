from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'gods_eye_backend.payments'
    label = 'payments'
    verbose_name = 'Payments & Fee Management'
    
    def ready(self):
        import gods_eye_backend.payments.signals