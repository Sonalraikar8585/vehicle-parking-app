# backend/utils/reports.py

import csv
import os
from datetime import datetime

EXPORT_FOLDER = os.path.join(os.getcwd(), 'exports')
os.makedirs(EXPORT_FOLDER, exist_ok=True)

def generate_html_report(name, total, most_used, cost):
    return f"""
    <html>
    <body>
        <h2>Monthly Parking Report for {name}</h2>
        <p>Total Spots Booked: <b>{total}</b></p>
        <p>Most Used Parking Lot: <b>{most_used}</b></p>
        <p>Total Amount Spent: <b>₹{cost:.2f}</b></p>
    </body>
    </html>
    """

def generate_csv(user_id, reservations):
    filename = f"user_{user_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.csv"
    filepath = os.path.join(EXPORT_FOLDER, filename)

    with open(filepath, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Reservation ID', 'Slot ID', 'Spot ID', 'Parking Time', 'Leaving Time', 'Cost'])
        for r in reservations:
            writer.writerow([
                r.id,
                r.spot.lot_id,
                r.spot.id,
                r.parking_time.strftime('%Y-%m-%d %H:%M'),
                r.leaving_time.strftime('%Y-%m-%d %H:%M') if r.leaving_time else 'N/A',
                r.cost or 0.0
            ])
    return filename
