from flask_mail import Message
from ext import db, mail
from models import User, Reservation
from datetime import datetime

def get_celery():
    from celery_app import celery
    return celery

@get_celery().task(name="tasks.reminders.send_daily_reminders")
def send_daily_reminders():
    today = datetime.utcnow().date()
    users = User.query.all()
    for user in users:
        booked_today = Reservation.query.filter(
            Reservation.user_id == user.id,
            db.func.date(Reservation.parking_time) == today
        ).first()
        if not booked_today:
            msg = Message(
                subject="🚗 Parking Reminder",
                recipients=[user.email],
                body="You haven’t booked a parking spot today. Please book now if needed!"
            )
            mail.send(msg)
