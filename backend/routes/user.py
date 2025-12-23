from flask import Blueprint, request, jsonify, send_from_directory
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from models import db, ParkingLot, ParkingSpot, Reservation, User
from utils.cache import cache_get, cache_set
import os
from ext import cache

user_bp = Blueprint('user', __name__, url_prefix='/api/user')

EXPORT_FOLDER = os.path.join(os.getcwd(), 'exports')
os.makedirs(EXPORT_FOLDER, exist_ok=True)


def get_user_id():
    return int(get_jwt_identity())


# ----------------------------
# Get All Reservations with Caching
# ----------------------------
@user_bp.route('/<int:id>/reservations', methods=['GET'])
def get_reservations(id):
    key = f"user:{id}:reservations"
    cached = cache_get(key)
    if cached:
        return jsonify(cached)

    reservations = Reservation.query.filter_by(user_id=id).all()
    data = [{
        "id": r.id,
        "spot_id": r.spot_id,
        "parking_time": r.parking_time.isoformat(),
        "leaving_time": r.leaving_time.isoformat() if r.leaving_time else None,
        "cost": r.cost
    } for r in reservations]

    cache_set(key, data, expiry=300)
    return jsonify(data)


# ----------------------------
# Get Parking Lots and Spot Counts
# ----------------------------
@user_bp.route('/lots', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix="user_lots")
def get_available_lots():
    lots = ParkingLot.query.all()
    data = []
    for lot in lots:
        total_spots = ParkingSpot.query.filter_by(lot_id=lot.id).count()
        available_spots = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
        data.append({
            'id': lot.id,
            'location': lot.name,
            'address': lot.address,
            'pincode': lot.pincode,
            'price': lot.price,
            'total_spots': total_spots,
            'available_spots': available_spots
        })
    return jsonify(data), 200


# ----------------------------
# Reserve Spot
# ----------------------------
@user_bp.route('/reserve', methods=['POST'])
@jwt_required()
def reserve_spot():
    user_id = get_user_id()
    data = request.get_json()
    lot_id = data.get('lot_id')

    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').first()
    if not spot:
        return jsonify({"error": "No available spots"}), 400

    spot.status = 'O'
    reservation = Reservation(
        user_id=user_id,
        spot_id=spot.id,
        parking_time=datetime.utcnow()
    )
    db.session.add(reservation)
    db.session.commit()

    return jsonify({
        "message": "Spot reserved",
        "reservation_id": reservation.id,
        "spot_id": spot.id,
        "lot_id": lot_id,
        "parking_time": reservation.parking_time.strftime("%Y-%m-%d %H:%M")
    })


# ----------------------------
# Release Spot
# ----------------------------
@user_bp.route('/release/<int:reservation_id>', methods=['POST'])
@jwt_required()
def release_spot(reservation_id):
    user_id = get_user_id()
    reservation = Reservation.query.get(reservation_id)
    if not reservation:
        return jsonify({"error": "Reservation not found"}), 404
    if reservation.user_id != user_id:
        return jsonify({"error": "Unauthorized release attempt"}), 403
    if reservation.leaving_time:
        return jsonify({"error": "Already released"}), 400

    reservation.leaving_time = datetime.utcnow()
    duration_hours = (reservation.leaving_time - reservation.parking_time).total_seconds() / 3600
    cost = round(duration_hours * reservation.spot.lot.price, 2)

    reservation.cost = cost

    spot = ParkingSpot.query.get(reservation.spot_id)
    if spot:
        spot.status = 'A'

    db.session.commit()


    return jsonify({
        "message": "Spot released",
        "duration_hours": round(duration_hours, 2),
        "cost": cost
    }), 200


# ----------------------------
# View History
# ----------------------------
@user_bp.route('/history', methods=['GET'])
@jwt_required()
def view_history():
    user_id = get_user_id()
    reservations = Reservation.query.filter_by(user_id=user_id).order_by(Reservation.parking_time.desc()).all()
    result = [{
        "reservation_id": r.id,
        "spot_id": r.spot_id,
        "lot_id": r.spot.lot_id,
        "parking_time": r.parking_time.strftime("%Y-%m-%d %H:%M"),
        "leaving_time": r.leaving_time.strftime("%Y-%m-%d %H:%M") if r.leaving_time else None,
        "cost": r.cost
    } for r in reservations]
    return jsonify(result), 200


# ----------------------------
# Chart Data for Frontend
# ----------------------------
@user_bp.route('/chart', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix=lambda: f"user_chart_{get_jwt_identity()}")
def user_chart():
    user_id = get_user_id()
    reservations = Reservation.query.filter_by(user_id=user_id).all()
    lot_count = {}
    for r in reservations:
        name = r.spot.lot.name
        lot_count[name] = lot_count.get(name, 0) + 1
    return jsonify({"labels": list(lot_count.keys()), "data": list(lot_count.values())})


# ----------------------------
# Export CSV (Triggers Celery Task)
# ----------------------------
@user_bp.route('/export', methods=['POST'])
@jwt_required()
def export_csv():
    user_id = get_user_id()

    # Import Celery send_task dynamically
    from celery_app import celery
    task = celery.send_task("tasks.export.export_parking_csv", args=[user_id])
    return jsonify({"message": "Export started", "task_id": task.id}), 202


# ----------------------------
# List CSV Files
# ----------------------------
@user_bp.route('/downloads', methods=['GET'])
@jwt_required()
def list_exports():
    user_id = get_user_id()
    if not os.path.exists(EXPORT_FOLDER):
        return jsonify([])
    files = os.listdir(EXPORT_FOLDER)
    user_files = [f for f in files if f.startswith(f'user_{user_id}_') and f.endswith('.csv')]
    return jsonify(user_files)


# ----------------------------
# Download a CSV File
# ----------------------------
@user_bp.route('/downloads/<filename>', methods=['GET'])
@jwt_required()
def download_file(filename):
    user_id = get_user_id()
    if not filename.startswith(f'user_{user_id}_') or not filename.endswith('.csv'):
        return jsonify({"error": "Unauthorized access"}), 403
    return send_from_directory(EXPORT_FOLDER, filename, as_attachment=True)
