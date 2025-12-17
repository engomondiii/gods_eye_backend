from django.core.mail import send_mail
from django.conf import settings
from gods_eye_backend.notifications.models import Notification, NotificationPreference


def send_custom_notification(recipient, title, message, notification_type='general',
                            send_email=False, send_sms=False, send_push=False,
                            student=None, payment_request=None, attendance_record=None,
                            data=None):
    """
    Send a custom notification to a user
    
    Args:
        recipient: CustomUser object
        title: Notification title
        message: Notification message
        notification_type: Type of notification
        send_email: Whether to send email
        send_sms: Whether to send SMS
        send_push: Whether to send push notification
        student: Optional related student
        payment_request: Optional related payment request
        attendance_record: Optional related attendance record
        data: Optional additional data (dict)
    
    Returns:
        Notification object
    """
    # Get user preferences
    preferences, created = NotificationPreference.objects.get_or_create(user=recipient)
    
    # Override with user preferences if not emergency
    if notification_type != 'emergency':
        channels = preferences.get_channels_for_type(notification_type)
        send_email = send_email and channels['email']
        send_sms = send_sms and channels['sms']
        send_push = send_push and channels['push']
    
    # Create notification
    notification = Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        notification_type=notification_type,
        send_email=send_email,
        send_sms=send_sms,
        send_push=send_push,
        in_app=True,
        student=student,
        payment_request=payment_request,
        attendance_record=attendance_record,
        data=data
    )
    
    # Send email
    if send_email:
        send_email_notification(notification)
    
    # Send SMS
    if send_sms:
        send_sms_notification(notification)
    
    # Send push
    if send_push:
        send_push_notification(notification)
    
    return notification


def send_attendance_notification(guardian, student, attendance_record):
    """
    Send attendance notification to guardian
    
    Args:
        guardian: Guardian object
        student: Student object
        attendance_record: AttendanceRecord object
    """
    if attendance_record.status == 'absent':
        title = f"Absence Alert: {student.full_name}"
        message = f"{student.full_name} was marked absent on {attendance_record.date}."
    elif attendance_record.status == 'late':
        title = f"Late Arrival: {student.full_name}"
        message = f"{student.full_name} arrived late on {attendance_record.date} ({attendance_record.minutes_late} minutes late)."
    else:
        title = f"Attendance Update: {student.full_name}"
        message = f"{student.full_name} was marked {attendance_record.get_status_display()} on {attendance_record.date}."
    
    data = {
        'student_id': student.id,
        'student_name': student.full_name,
        'attendance_id': attendance_record.id,
        'status': attendance_record.status,
        'date': str(attendance_record.date)
    }
    
    return send_custom_notification(
        recipient=guardian.user,
        title=title,
        message=message,
        notification_type='attendance',
        send_email=True,
        send_sms=True,
        send_push=True,
        student=student,
        attendance_record=attendance_record,
        data=data
    )


def send_payment_notification(payment_request, notification_type='payment_request_created'):
    """
    Send payment notification to guardian
    
    Args:
        payment_request: PaymentRequest object
        notification_type: Type of payment notification
    """
    student = payment_request.student
    guardian = payment_request.guardian
    
    if notification_type == 'payment_request_created':
        title = f"New Payment Request: {payment_request.title}"
        message = f"A payment request of KES {payment_request.total_amount:,.2f} has been created for {student.full_name}. Due date: {payment_request.due_date}."
    
    elif notification_type == 'payment_reminder':
        title = f"Payment Reminder: {payment_request.title}"
        message = f"Reminder: Payment of KES {payment_request.balance:,.2f} is due on {payment_request.due_date} for {student.full_name}."
    
    elif notification_type == 'payment_overdue':
        title = f"Overdue Payment: {payment_request.title}"
        message = f"Payment of KES {payment_request.balance:,.2f} for {student.full_name} is overdue. Please make payment as soon as possible."
    
    elif notification_type == 'payment_received':
        title = f"Payment Received: {payment_request.title}"
        message = f"Payment of KES {payment_request.amount_paid:,.2f} received for {student.full_name}. Balance: KES {payment_request.balance:,.2f}."
    
    else:
        title = f"Payment Update: {payment_request.title}"
        message = f"Payment status updated for {student.full_name}."
    
    data = {
        'student_id': student.id,
        'student_name': student.full_name,
        'payment_request_id': payment_request.id,
        'total_amount': str(payment_request.total_amount),
        'amount_paid': str(payment_request.amount_paid),
        'balance': str(payment_request.balance),
        'due_date': str(payment_request.due_date),
        'status': payment_request.status
    }
    
    return send_custom_notification(
        recipient=guardian.user,
        title=title,
        message=message,
        notification_type='payment',
        send_email=True,
        send_sms=True,
        send_push=True,
        student=student,
        payment_request=payment_request,
        data=data
    )


def send_email_notification(notification):
    """
    Send email notification
    
    Args:
        notification: Notification object
    """
    try:
        subject = f"[God's Eye] {notification.title}"
        message = notification.message
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [notification.recipient.email]
        
        send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        
        notification.mark_email_sent()
        
    except Exception as e:
        print(f"Failed to send email: {e}")


def send_sms_notification(notification):
    """
    Send SMS notification
    
    Args:
        notification: Notification object
    """
    # TODO: Implement SMS gateway integration (e.g., Africa's Talking)
    try:
        phone_number = notification.recipient.phone
        message = f"{notification.title}\n\n{notification.message}"
        
        # Placeholder for SMS sending
        print(f"SMS to {phone_number}: {message}")
        
        notification.mark_sms_sent()
        
    except Exception as e:
        print(f"Failed to send SMS: {e}")


def send_push_notification(notification):
    """
    Send push notification
    
    Args:
        notification: Notification object
    """
    # TODO: Implement push notification (e.g., Firebase Cloud Messaging)
    try:
        # Placeholder for push notification
        print(f"Push notification to {notification.recipient.username}: {notification.title}")
        
        notification.mark_push_sent()
        
    except Exception as e:
        print(f"Failed to send push notification: {e}")


def send_bulk_notification(recipients, title, message, notification_type='general',
                          send_email=False, send_sms=False, send_push=False):
    """
    Send notification to multiple recipients
    
    Args:
        recipients: List of CustomUser objects
        title: Notification title
        message: Notification message
        notification_type: Type of notification
        send_email: Whether to send email
        send_sms: Whether to send SMS
        send_push: Whether to send push notification
    
    Returns:
        List of Notification objects
    """
    notifications = []
    
    for recipient in recipients:
        notification = send_custom_notification(
            recipient=recipient,
            title=title,
            message=message,
            notification_type=notification_type,
            send_email=send_email,
            send_sms=send_sms,
            send_push=send_push
        )
        notifications.append(notification)
    
    return notifications