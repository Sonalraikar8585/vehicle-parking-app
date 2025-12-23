# backend/celery_beat.py
from backend.celery import celery_app
from celery.schedules import crontab

celery_app.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'jobs.tasks.reminder_tasks.send_daily_reminders',
        'schedule': crontab(hour=18, minute=0),
    },
    'send-monthly-report': {
        'task': 'jobs.tasks.reminder_tasks.send_monthly_report',
        'schedule': crontab(day_of_month=1, hour=9, minute=0),
    }
}
