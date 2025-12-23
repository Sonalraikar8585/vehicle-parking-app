# backend/celeryconfig.py
from celery.schedules import crontab

beat_schedule = {
    'daily_reminder': {
        'task': 'tasks.send_daily_reminders',
        'schedule': crontab(hour=18, minute=0),
    },
    'monthly_report': {
        'task': 'tasks.send_monthly_report',
        'schedule': crontab(day_of_month=1, hour=7, minute=0),
    },
}

timezone = 'Asia/Kolkata'
