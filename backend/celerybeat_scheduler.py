from celery.schedules import crontab
from backend.celery_app import celery

celery.conf.beat_schedule = {
    'daily-reminder-every-evening': {
        'task': 'jobs.tasks.send_daily_reminders',
        'schedule': crontab(hour=18, minute=0),  # 6 PM daily
    },
    'monthly-report-1st-day': {
        'task': 'jobs.tasks.send_monthly_report',
        'schedule': crontab(hour=9, minute=0, day_of_month='1'),  # 1st of month
    },
}