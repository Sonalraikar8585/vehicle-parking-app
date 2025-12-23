from celery_app import celery
from tasks.export import export_parking_csv
from tasks.reminders import send_daily_reminders
from tasks.reports import send_monthly_reports

celery.task(name="tasks.export.export_parking_csv")(export_parking_csv)
celery.task(name="tasks.reminders.send_daily_reminders")(send_daily_reminders)
celery.task(name="tasks.reports.send_monthly_reports")(send_monthly_reports)
