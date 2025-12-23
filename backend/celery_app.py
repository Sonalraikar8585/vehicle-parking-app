from celery import Celery
from app_factory import create_app
from config import Config
from celery.schedules import crontab

flask_app = create_app()

celery = Celery(
    'vehicle_app',
    broker=Config.broker_url,
    backend=Config.result_backend
)
celery.conf.update(flask_app.config)

class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)

celery.Task = ContextTask

# Import after celery defined
import tasks.reminders  # your daily reminder tasks
import tasks.export     # your CSV export tasks
import tasks.tasks      # ✅ <-- this is the one with send_monthly_activity_reports


celery.conf.beat_schedule = {
    'daily-reminder-task': {
        'task': 'tasks.reminders.send_daily_reminders',
        'schedule': crontab(minute='*/2'),
    },
    'monthly-report-task': {
        'task': 'tasks.reports.send_monthly_reports',
        'schedule': crontab(day_of_month='1', hour='8', minute='0'),
    },
}
