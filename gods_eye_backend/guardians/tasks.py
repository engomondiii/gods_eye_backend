from celery import shared_task
from django.utils import timezone
from gods_eye_backend.guardians.models import GuardianLinkRequest


@shared_task
def expire_guardian_link_requests():
    """
    Celery task to expire pending guardian link requests after 24 hours
    Runs every hour
    """
    now = timezone.now()
    
    # Find expired requests
    expired_requests = GuardianLinkRequest.objects.filter(
        status='pending',
        expires_at__lt=now
    )
    
    count = expired_requests.count()
    
    # Update status
    expired_requests.update(
        status='expired',
        rejection_reason='Request expired after 24 hours'
    )
    
    return f'Expired {count} guardian link requests'