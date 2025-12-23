from backend.celery import celery_app
from celery_worker import make_celery, flask_app
from models import db, User, ParkingLot
from flask_mail import Message
from ext import mail
from datetime import datetime, timedelta

make_celery(flask_app)

@celery_app.task()
def send_daily_reminders():
    inactive_since = datetime.utcnow() - timedelta(days=1)
    inactive_users = User.query.filter(User.last_login < inactive_since).all()

    for user in inactive_users:
        msg = Message(
            subject="Parking Reminder",
            recipients=[user.email],
            body=f"Hi {user.username}, you haven’t booked a parking spot recently. Check for available lots today!"
        )
        mail.send(msg)
