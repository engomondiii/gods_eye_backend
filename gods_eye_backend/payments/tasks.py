from celery import shared_task
from django.utils import timezone
from datetime import date, timedelta
from gods_eye_backend.payments.models import PaymentRequest
from gods_eye_backend.core.constants import PAYMENT_STATUS


@shared_task
def update_overdue_payments():
    """
    Celery task to mark overdue payments
    Runs daily at midnight
    """
    today = date.today()
    
    # Find overdue payments
    overdue_payments = PaymentRequest.objects.filter(
        status__in=[PAYMENT_STATUS.PENDING, PAYMENT_STATUS.PARTIALLY_PAID],
        due_date__lt=today
    )
    
    count = overdue_payments.count()
    
    # Mark as overdue
    overdue_payments.update(status=PAYMENT_STATUS.OVERDUE)
    
    return f'Marked {count} payments as overdue'


@shared_task
def send_payment_reminders():
    """
    Send payment reminders 3 days before due date
    Runs daily at 8:00 AM
    """
    from gods_eye_backend.notifications.utils import send_payment_notification
    
    reminder_date = date.today() + timedelta(days=3)
    
    # Get payments due in 3 days
    upcoming_payments = PaymentRequest.objects.filter(
        status__in=[PAYMENT_STATUS.PENDING, PAYMENT_STATUS.PARTIALLY_PAID],
        due_date=reminder_date
    )
    
    notification_count = 0
    
    for payment_request in upcoming_payments:
        try:
            send_payment_notification(
                payment_request=payment_request,
                notification_type='payment_reminder'
            )
            notification_count += 1
        except Exception as e:
            print(f"Failed to send reminder for payment {payment_request.id}: {e}")
    
    return f'Sent {notification_count} payment reminders'


@shared_task
def send_overdue_notifications():
    """
    Send notifications for overdue payments
    Runs daily at 9:00 AM
    """
    from gods_eye_backend.notifications.utils import send_payment_notification
    
    # Get overdue payments
    overdue_payments = PaymentRequest.objects.filter(
        status=PAYMENT_STATUS.OVERDUE
    )
    
    notification_count = 0
    
    for payment_request in overdue_payments:
        try:
            send_payment_notification(
                payment_request=payment_request,
                notification_type='payment_overdue'
            )
            notification_count += 1
        except Exception as e:
            print(f"Failed to send overdue notice for payment {payment_request.id}: {e}")
    
    return f'Sent {notification_count} overdue notifications'