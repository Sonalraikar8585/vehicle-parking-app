# tasks/export.py

from flask_mail import Message
from ext import db, mail
from models import User, Reservation
from datetime import datetime
import os, csv

EXPORT_FOLDER = os.path.join(os.getcwd(), "exports")
os.makedirs(EXPORT_FOLDER, exist_ok=True)

def export_parking_csv(user_id):
    print(f"Exporting for {user_id}")
    user = User.query.get(user_id)
    if not user:
        return

    reservations = Reservation.query.filter_by(user_id=user_id).all()
    filename = f"user_{user_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(EXPORT_FOLDER, filename)

    with open(filepath, "w", newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Reservation ID", "Spot ID", "Lot", "Parking Time", "Leaving Time", "Cost"])
        for r in reservations:
            writer.writerow([
                r.id,
                r.spot_id,
                r.spot.lot.name if r.spot and r.spot.lot else "N/A",
                r.parking_time.strftime("%Y-%m-%d %H:%M"),
                r.leaving_time.strftime("%Y-%m-%d %H:%M") if r.leaving_time else "",
                r.cost or 0
            ])
    msg = Message(
        subject="📁 Parking CSV Ready",
        recipients=[user.email],
        body=f"CSV generated at: {filepath}"
    )
    mail.send(msg)
