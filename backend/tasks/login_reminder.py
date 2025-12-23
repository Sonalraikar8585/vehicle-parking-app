# backend/tasks/login_reminder.py

from time import sleep
from flask_mail import Message
from backend.ext import db, mail
from backend.models import User, Reservation
from datetime import datetime
from backend.celery_config import celery_app

@celery_app.task
def login_check_reminder(user_id, email):
    sleep(120)
    today = datetime.utcnow().date()
    booking = Reservation.query.filter(
        Reservation.user_id == user_id,
        db.func.date(Reservation.parking_time) == today
    ).first()
    if not booking:
        msg = Message("⏰ Forgot to book?", recipients=[email], body="Hey! You logged in but haven't booked a parking slot today.")
        mail.send(msg)
