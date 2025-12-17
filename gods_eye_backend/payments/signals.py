from django.db.models.signals import post_save
from django.dispatch import receiver
from gods_eye_backend.payments.models import PaymentRequest, Payment


@receiver(post_save, sender=Payment)
def update_payment_request_on_payment(sender, instance, created, **kwargs):
    """
    Update payment request when a payment is verified
    """
    if instance.status == 'completed' and instance.verified_at:
        payment_request = instance.payment_request
        
        # Recalculate total paid
        total_paid = payment_request.payments.filter(
            status='completed'
        ).aggregate(total=models.Sum('amount'))['total'] or 0
        
        payment_request.amount_paid = total_paid
        payment_request.update_status()


@receiver(post_save, sender=PaymentRequest)
def send_payment_request_notification(sender, instance, created, **kwargs):
    """
    Send notification when payment request is created
    """
    if created:
        from gods_eye_backend.notifications.utils import send_payment_notification
        
        try:
            send_payment_notification(
                payment_request=instance,
                notification_type='payment_request_created'
            )
        except Exception as e:
            print(f"Failed to send payment notification: {e}")