import os
from celery import Celery
from celery.schedules import crontab

# Set the default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gods_eye_backend.settings')

app = Celery('gods_eye_backend')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat Schedule
app.conf.beat_schedule = {
    # ✅ PHASE 6: ATTENDANCE TASKS
    'auto-mark-absent-students': {
        'task': 'gods_eye_backend.attendance.tasks.auto_mark_absent_students',
        'schedule': crontab(hour=16, minute=0),  # 4:00 PM daily
    },
    'send-absent-notifications': {
        'task': 'gods_eye_backend.attendance.tasks.send_absent_notifications',
        'schedule': crontab(hour=17, minute=0),  # 5:00 PM daily
    },
    'expire-otc-codes': {
        'task': 'gods_eye_backend.otc.tasks.expire_otc_codes',
        'schedule': crontab(minute='*/1'),  # Every minute
    },
    
    # ✅ PHASE 5: GUARDIAN TASKS
    'expire-guardian-link-requests': {
        'task': 'gods_eye_backend.guardians.tasks.expire_guardian_link_requests',
        'schedule': crontab(hour='*/1'),  # Every hour
    },
    
    # ✅ PHASE 7: PAYMENT TASKS
    'update-overdue-payments': {
        'task': 'gods_eye_backend.payments.tasks.update_overdue_payments',
        'schedule': crontab(hour=0, minute=0),  # Midnight daily
    },
    'send-payment-reminders': {
        'task': 'gods_eye_backend.payments.tasks.send_payment_reminders',
        'schedule': crontab(hour=8, minute=0),  # 8:00 AM daily
    },
    'send-overdue-notifications': {
        'task': 'gods_eye_backend.payments.tasks.send_overdue_notifications',
        'schedule': crontab(hour=9, minute=0),  # 9:00 AM daily
    },
    
    # ✅ PHASE 8: ANALYTICS TASKS (NEW)
    'compute-daily-analytics': {
        'task': 'gods_eye_backend.analytics.tasks.compute_daily_analytics',
        'schedule': crontab(hour=2, minute=0),  # 2:00 AM daily
    },
    'compute-weekly-analytics': {
        'task': 'gods_eye_backend.analytics.tasks.compute_weekly_analytics',
        'schedule': crontab(day_of_week=1, hour=3, minute=0),  # Monday 3:00 AM
    },
    'compute-monthly-analytics': {
        'task': 'gods_eye_backend.analytics.tasks.compute_monthly_analytics',
        'schedule': crontab(day_of_month=1, hour=4, minute=0),  # 1st of month 4:00 AM
    },
    'cleanup-analytics-cache': {
        'task': 'gods_eye_backend.analytics.tasks.cleanup_analytics_cache',
        'schedule': crontab(hour='*/1'),  # Every hour
    },
}

app.conf.timezone = 'Africa/Nairobi'


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')