# backend/utils.py
from models import ParkingHistory
import csv
from flask import render_template

def generate_html_report(user_id):
    data = ParkingHistory.query.filter_by(user_id=user_id).all()
    total_cost = sum(d.cost for d in data)
    most_used_lot = max(set(d.lot_name for d in data), key=lambda x: [d.lot_name for d in data].count)
    return render_template("monthly_report.html", data=data, cost=total_cost, lot=most_used_lot)

def generate_csv_file(user_id):
    data = ParkingHistory.query.filter_by(user_id=user_id).all()
    filepath = f"csv/user_{user_id}_parking.csv"
    with open(filepath, mode='w') as file:
        writer = csv.writer(file)
        writer.writerow(['slot_id', 'spot_id', 'parking_timestamp', 'leaving_timestamp', 'cost', 'remarks'])
        for d in data:
            writer.writerow([d.slot_id, d.spot_id, d.parking_time, d.leaving_time, d.cost, d.remarks])
    return filepath
