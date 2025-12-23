from backend.celery import celery_app
from celery_worker import make_celery, flask_app
from models import db, User, ParkingSlot, ParkingLot
from flask_mail import Message
from ext import mail
from flask import render_template_string
from datetime import datetime, timedelta

make_celery(flask_app)

@celery_app.task()
def send_monthly_reports():
    users = User.query.all()
    for user in users:
        now = datetime.utcnow()
        start = now.replace(day=1)
        end = (start + timedelta(days=32)).replace(day=1)

        slots = ParkingSlot.query.filter(ParkingSlot.user_id == user.id,
                                         ParkingSlot.timestamp >= start,
                                         ParkingSlot.timestamp < end).all()

        total_spent = sum(slot.cost for slot in slots)
        most_used = max(
            set(slots), key=lambda x: slots.count(x.spot_id), default=None
        )

        html_report = f"""
        <h2>Monthly Activity Report</h2>
        <p>Hello {user.username},</p>
        <p>Bookings this month: {len(slots)}</p>
        <p>Total spent: ₹{total_spent}</p>
        <p>Most used lot: {most_used.spot_id if most_used else 'N/A'}</p>
        """

        msg = Message(
            subject="Your Monthly Parking Report",
            recipients=[user.email],
            html=html_report
        )
        mail.send(msg)
