
from flask_mail import Message
from ext import mail, db
from models import User, ParkingLot, Reservation
from datetime import datetime, timedelta
from flask import current_app
import csv
import os
from celery_instance import celery
# ====================
# 1. Daily Reminders
# ====================
@celery.task
def send_daily_reminders():
    with current_app.app_context():
        users = User.query.all()
        for user in users:
            # If user has NO reservation in current day
            today = datetime.utcnow().date()
            reservation = Reservation.query.filter(
                Reservation.user_id == user.id,
                Reservation.parking_time >= datetime(today.year, today.month, today.day),
                Reservation.parking_time < datetime(today.year, today.month, today.day) + timedelta(days=1)
            ).first()
            if not reservation:
                # Send reminder mail
                msg = Message(
                    subject='Vehicle Parking Reminder',
                    recipients=[user.email],
                    body=f"Hello {user.username},\nDon't forget to book your parking spot today if needed!",
                )
                mail.send(msg)

# ==========================
# 2. Monthly Activity Report
# ==========================
from flask import render_template_string

@celery.task
def send_monthly_report():
    with current_app.app_context():
        first_day = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_month = (first_day - timedelta(days=1)).replace(day=1)
        users = User.query.all()
        for user in users:
            reservations = Reservation.query.filter(
                Reservation.user_id == user.id,
                Reservation.parking_time >= last_month,
                Reservation.parking_time < first_day
            ).all()
            total = len(reservations)
            total_amount = sum(r.cost or 0 for r in reservations)
            lot_counts = {}
            for r in reservations:
                lot_id = r.spot.lot_id if r.spot else None
                if lot_id:
                    lot_counts[lot_id] = lot_counts.get(lot_id, 0) + 1
            most_used_lot = None
            if lot_counts:
                lot_obj = ParkingLot.query.get(max(lot_counts, key=lot_counts.get))
                most_used_lot = lot_obj.name if lot_obj else None

            html = render_template_string("""
            <h2>Monthly Parking Activity Report</h2>
            <p>Hello {{username}}, here is your parking summary for last month:</p>
            <ul>
                <li>Total spots booked: {{total}}</li>
                <li>Total spent: ₹{{total_amount}}</li>
                <li>Most used lot: {{most_used_lot or "N/A"}}</li>
            </ul>
            """, username=user.username, total=total, total_amount=total_amount, most_used_lot=most_used_lot)

            msg = Message(
                subject='Your Monthly Vehicle Parking Report',
                recipients=[user.email],
                html=html,
            )
            mail.send(msg)

# ===========================
# 3. User Triggered CSV Export
# ===========================
@celery.task
def export_parking_csv(user_id, user_email):
    with current_app.app_context():
        user = User.query.get(user_id)
        reservations = Reservation.query.filter_by(user_id=user_id).all()
        filename = f"user_{user_id}_parking_history.csv"
        filepath = os.path.join("exports", filename)
        os.makedirs("exports", exist_ok=True)
        with open(filepath, "w", newline="") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Reservation ID", "Spot ID", "Parking Time", "Leaving Time", "Cost"])
            for r in reservations:
                writer.writerow([
                    r.id, r.spot_id, r.parking_time, r.leaving_time, r.cost
                ])
        # Notify user (send mail with download info)
        msg = Message(
            subject="Your Parking CSV Export is Ready",
            recipients=[user_email],
            body=f"Hi {user.username},\nYour parking history CSV is ready. File: {filename}\nAsk admin if you need the file.",
        )
        mail.send(msg)
        # Optionally: You can provide the file as a download endpoint if serving files via Flask.