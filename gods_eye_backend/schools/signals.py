from django.db.models.signals import post_save
from django.dispatch import receiver
from gods_eye_backend.schools.models import School, SchoolSettings


@receiver(post_save, sender=School)
def create_school_settings(sender, instance, created, **kwargs):
    """
    Auto-create SchoolSettings when a School is created
    """
    if created:
        SchoolSettings.objects.create(school=instance)