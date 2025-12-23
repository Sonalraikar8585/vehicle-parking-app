# backend/tasks.py
from celery_app import celery_app
from flask_mail import Message
from app import create_app, db
from models import User, ParkingHistory
from utils import generate_html_report, generate_csv_file
from mailer import mail

app = create_app()
app.app_context().push()

@celery_app.task
def send_daily_reminders():
    users = User.query.all()
    for user in users:
        if not user_has_recent_parking(user.id):
            msg = Message(subject="Reminder to Book Parking",
                          sender="noreply@parkingapp.com",
                          recipients=[user.email],
                          body="Hi! Don’t forget to book your parking today.")
            mail.send(msg)

@celery_app.task
def send_monthly_report():
    users = User.query.all()
    for user in users:
        html = generate_html_report(user.id)
        msg = Message(subject="Your Monthly Parking Report",
                      sender="noreply@parkingapp.com",
                      recipients=[user.email],
                      html=html)
        mail.send(msg)

@celery_app.task
def export_user_data_csv(user_id):
    filepath = generate_csv_file(user_id)
    # You can send mail or in-app alert once done
    return f"CSV ready at: {filepath}"
