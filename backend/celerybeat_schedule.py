from celery.schedules import crontab
from backend.celery import celery_app

celery_app.conf.beat_schedule = {
    'daily-reminder-job': {
        'task': 'jobs.tasks.reminder_tasks.send_daily_reminders',
        'schedule': crontab(hour=18, minute=0),  # every day 6PM
    },
    'monthly-report-job': {
        'task': 'jobs.tasks.report_tasks.send_monthly_reports',
        'schedule': crontab(day_of_month=1, hour=9, minute=0),  # 1st of month 9AM
    },
}
