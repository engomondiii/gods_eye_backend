from celery import shared_task
from django.utils import timezone
from gods_eye_backend.otc.models import OneTimeCode


@shared_task
def expire_otc_codes():
    """
    Celery task to expire OTC codes
    Runs every minute
    """
    now = timezone.now()
    
    # Find expired codes
    expired_codes = OneTimeCode.objects.filter(
        is_active=True,
        is_used=False,
        expires_at__lt=now
    )
    
    count = expired_codes.count()
    
    # Mark as inactive
    expired_codes.update(is_active=False)
    
    return f'Expired {count} OTC codes'