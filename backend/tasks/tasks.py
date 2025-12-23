import os
import csv
from datetime import datetime
from flask_mail import Message

from celery_app import celery
from ext import mail, db
from models import User, Reservation
from utils.reports import generate_html_report
from utils.mail import send_email

EXPORT_FOLDER = os.path.join(os.getcwd(), "exports")
os.makedirs(EXPORT_FOLDER, exist_ok=True)


@celery.task(name="tasks.tasks.send_daily_reminders")
def send_daily_reminders():
    print("📧 Sending daily reminders...")

    users = User.query.all()
    for user in users:
        recent = Reservation.query.filter_by(user_id=user.id)\
            .order_by(Reservation.parking_time.desc()).first()

        if not recent:
            name = getattr(user, 'name', user.email)  # fallback if .name not defined
            msg = Message(
                subject="⏰ Daily Parking Reminder",
                recipients=[user.email],
                body=f"Hello {name},\n\nYou haven't booked a parking spot yet. Don't forget to reserve one today!"
            )
            mail.send(msg)
            print(f"✅ Sent reminder to {user.email}")
        else:
            print(f"⏩ Skipping user {user.email}, has recent booking.")


@celery.task(name="tasks.tasks.send_monthly_activity_reports")
def send_monthly_activity_reports():
    print("📊 Sending monthly reports...")

    users = User.query.all()
    for user in users:
        reservations = Reservation.query.filter_by(user_id=user.id).all()
        total = len(reservations)
        total_cost = sum(r.cost or 0 for r in reservations)
        lot_usage = {}

        for r in reservations:
            try:
                lot_name = r.spot.lot.name
                lot_usage[lot_name] = lot_usage.get(lot_name, 0) + 1
            except AttributeError:
                pass  # in case spot/lot data is incomplete

        most_used = max(lot_usage, key=lot_usage.get) if lot_usage else "N/A"
        name = getattr(user, 'name', user.email)

        html = f"""
        <h3>Monthly Parking Report for {name}</h3>
        <p>Total Reservations: <b>{total}</b></p>
        <p>Total Amount Spent: <b>₹{total_cost}</b></p>
        <p>Most Used Lot: <b>{most_used}</b></p>
        """

        msg = Message(
            subject="📈 Monthly Parking Report",
            recipients=[user.email],
            html=html
        )
        mail.send(msg)
        print(f"✅ Report sent to {user.email}")

import os
import csv
from datetime import datetime
from flask_mail import Message
from celery_app import celery
from ext import mail, db
from models import User, Reservation

EXPORT_FOLDER = os.path.join(os.getcwd(), "exports")
os.makedirs(EXPORT_FOLDER, exist_ok=True)

@celery.task(name="tasks.tasks.export_parking_csv")
def export_parking_csv(user_id):
    print(f"📤 Exporting CSV for user_id={user_id}...")

    user = User.query.get(user_id)
    if not user:
        print(f"❌ No user found with ID {user_id}")
        return

    reservations = Reservation.query.filter_by(user_id=user_id).all()
    filename = f"user_{user_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(EXPORT_FOLDER, filename)

    with open(filepath, "w", newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Reservation ID", "Spot ID", "Lot", "Parking Time", "Leaving Time", "Cost"])

        for r in reservations:
            try:
                writer.writerow([
                    r.id,
                    r.spot_id,
                    r.spot.lot.name if r.spot and r.spot.lot else "N/A",
                    r.parking_time.strftime("%Y-%m-%d %H:%M"),
                    r.leaving_time.strftime("%Y-%m-%d %H:%M") if r.leaving_time else "",
                    r.cost or 0
                ])
            except Exception as e:
                print(f"⚠️ Skipping reservation {r.id}: {e}")

    msg = Message(
        subject="📁 Parking Export Ready",
        recipients=[user.email],
        body=f"Hello {user.email},\n\nYour parking reservation history CSV has been generated.\n\nLocation: {filepath}"
    )
    mail.send(msg)
    print(f"✅ CSV exported and email sent to {user.email}")
