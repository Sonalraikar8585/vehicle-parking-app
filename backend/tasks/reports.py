from flask_mail import Message
from ext import db, mail
from models import User, Reservation
from utils.reports import generate_html_report

def get_celery():
    from celery_app import celery
    return celery

@get_celery().task(name="tasks.reports.send_monthly_reports")
def send_monthly_reports():
    users = User.query.all()
    for user in users:
        html = generate_html_report(user.id)
        msg = Message(
            subject="📊 Your Monthly Parking Report",
            recipients=[user.email],
            html=html
        )
        mail.send(msg)
