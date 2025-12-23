# backend/routes/admin.py
from ext import cache

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from ext import db
from models import ParkingLot, ParkingSpot, User


admin_bp = Blueprint('admin', __name__)

def admin_only():
    claims = get_jwt()
    return claims.get("role") == "admin"

# ---- Parking Lots ----
@admin_bp.route('/lots', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix="admin_all_lots")
def get_all_lots():
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403
    lots = ParkingLot.query.all()
    return jsonify([{
        "id": lot.id,
        "name": lot.name,
        "price": lot.price,
        "address": lot.address,
        "pincode": lot.pincode,
        "number_of_spots": lot.number_of_spots
    } for lot in lots]), 200

@admin_bp.route('/lots/<int:lot_id>/spots', methods=['GET'])
@jwt_required()
def get_spots_in_lot(lot_id):
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403
    spots = ParkingSpot.query.filter_by(lot_id=lot_id).all()
    return jsonify([{"id": s.id, "status": s.status} for s in spots]), 200

@admin_bp.route('/create_lot', methods=['POST'])
@jwt_required()
def create_lot():
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403

    data = request.get_json()
    required_fields = ['name', 'address', 'pincode', 'price', 'number_of_spots']
    for field in required_fields:
        if field not in data or not str(data[field]).strip():
            return jsonify({"error": f"Missing or empty field: {field}"}), 422

    try:
        new_lot = ParkingLot(
            name=data['name'].strip(),
            address=data['address'].strip(),
            pincode=data['pincode'].strip(),
            price=float(data['price']),
            number_of_spots=int(data['number_of_spots'])
        )
        db.session.add(new_lot)
        db.session.commit()

        for _ in range(new_lot.number_of_spots):
            db.session.add(ParkingSpot(lot_id=new_lot.id, status='A'))
        db.session.commit()

        return jsonify({"message": "Lot created", "lot_id": new_lot.id}), 201
    except Exception as e:
        print("❌ Error creating lot:", str(e))
        return jsonify({"error": "Failed to create lot"}), 500

@admin_bp.route('/update_lot/<int:lot_id>', methods=['PUT'])
@jwt_required()
def update_lot(lot_id):
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403

    lot = ParkingLot.query.get_or_404(lot_id)
    data = request.get_json()

    try:
        lot.name = data.get('name', lot.name).strip()
        lot.address = data.get('address', lot.address).strip()
        lot.pincode = data.get('pincode', lot.pincode).strip()
        lot.price = float(data.get('price', lot.price))

        new_spots = int(data.get('number_of_spots', lot.number_of_spots))
        diff = new_spots - lot.number_of_spots

        if diff > 0:
            for _ in range(diff):
                db.session.add(ParkingSpot(lot_id=lot.id, status='A'))
        elif diff < 0:
            removable = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').limit(abs(diff)).all()
            for s in removable:
                db.session.delete(s)

        lot.number_of_spots = new_spots
        db.session.commit()

        return jsonify({"message": "Lot updated"}), 200
    except Exception as e:
        print("❌ Update lot error:", str(e))
        return jsonify({"error": "Update failed"}), 500

@admin_bp.route('/delete_lot/<int:lot_id>', methods=['DELETE'])
@jwt_required()
def delete_lot(lot_id):
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403

    lot = ParkingLot.query.get(lot_id)
    if not lot:
        return jsonify({"error": "Lot not found"}), 404

    occupied = ParkingSpot.query.filter_by(lot_id=lot_id, status='O').count()
    if occupied > 0:
        return jsonify({"error": "Cannot delete. Spots are still occupied."}), 400

    ParkingSpot.query.filter_by(lot_id=lot.id).delete()
    db.session.delete(lot)
    db.session.commit()

    return jsonify({"message": "Lot deleted"}), 200

# ---- Users ----
@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix="admin_all_users")
def get_all_users():
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403
    try:
        users = User.query.all()
        return jsonify([{
            "id": u.id,
            "username": u.username,
            "email": u.email
        } for u in users]), 200
    except Exception as e:
        print("❌ Fetch users error:", e)
        return jsonify({"error": "Could not fetch users"}), 500

# ---- Chart ----

@admin_bp.route('/chart', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix="admin_chart")
def admin_chart():
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403
    lots = ParkingLot.query.all()
    return jsonify({
        "labels": [lot.name for lot in lots],
        "data": [ParkingSpot.query.filter_by(lot_id=lot.id, status='O').count() for lot in lots]
    }), 200

@admin_bp.route('/spot/<int:spot_id>/details', methods=['GET'])
@jwt_required()
def get_occupied_spot_details(spot_id):
    if not admin_only():
        return jsonify({"error": "Unauthorized"}), 403

    spot = ParkingSpot.query.get(spot_id)
    if not spot or spot.status != 'O':
        return jsonify({"error": "Spot is not occupied or not found"}), 404

    reservation = Reservation.query.filter_by(spot_id=spot_id).order_by(Reservation.parking_time.desc()).first()
    if not reservation:
        return jsonify({"error": "No reservation found for this spot"}), 404

    user = User.query.get(reservation.user_id)

    return jsonify({
        "spot_id": spot.id,
        "lot_name": spot.lot.name,
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
        },
        "parking_time": reservation.parking_time.strftime("%Y-%m-%d %H:%M"),
        "leaving_time": reservation.leaving_time.strftime("%Y-%m-%d %H:%M") if reservation.leaving_time else None,
        "cost": reservation.cost or 0
    }), 200
