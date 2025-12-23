from flask import request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from models import User, ParkingLot, ParkingSpot, Reservation
from app import db
from datetime import datetime


def register_routes(app):

    # ---------- AUTH ----------
    @app.route('/api/register', methods=['POST'])
    def register():
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        if User.query.filter_by(username=username).first():
            return jsonify({'message': 'User already exists'}), 400

        new_user = User(username=username, password_hash=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()

        return jsonify({'message': 'User registered successfully'}), 201

    @app.route('/api/login', methods=['POST'])
    def login():
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            token = create_access_token(identity=username)
            return jsonify({'token': token, 'role': user.role})
        return jsonify({'message': 'Invalid credentials'}), 401

    # ---------- DASHBOARD ----------
    @app.route('/api/dashboard', methods=['GET'])
    @jwt_required()
    def dashboard():
        current_user = get_jwt_identity()
        return jsonify({'message': f'Welcome {current_user} to the Vehicle Parking System'})


    # ---------- ADMIN: PARKING LOT CRUD ----------
    @app.route('/api/lots', methods=['GET'])
    @jwt_required()
    def get_lots():
        lots = ParkingLot.query.all()
        return jsonify([
            {
                'id': lot.id,
                'location': lot.location,
                'price': lot.price,
                'num_spots': lot.num_spots,
                'address': lot.address,
                'pin_code': lot.pin_code
            } for lot in lots
        ])

    @app.route('/api/lots', methods=['POST'])
    @jwt_required()
    def create_lot():
        data = request.get_json()
        lot = ParkingLot(**data)
        db.session.add(lot)
        db.session.commit()
        return jsonify({'message': 'Parking lot added', 'id': lot.id}), 201

    @app.route('/api/lots/<int:lot_id>', methods=['PUT'])
    @jwt_required()
    def update_lot(lot_id):
        data = request.get_json()
        lot = ParkingLot.query.get_or_404(lot_id)
        for key in data:
            setattr(lot, key, data[key])
        db.session.commit()
        return jsonify({'message': 'Parking lot updated'})

    @app.route('/api/lots/<int:lot_id>', methods=['DELETE'])
    @jwt_required()
    def delete_lot(lot_id):
        lot = ParkingLot.query.get_or_404(lot_id)
        db.session.delete(lot)
        db.session.commit()
        return jsonify({'message': 'Parking lot deleted'})


    # ---------- ADMIN: PARKING SPOT CRUD ----------
    @app.route('/api/spots', methods=['GET'])
    @jwt_required()
    def get_spots():
        spots = ParkingSpot.query.all()
        return jsonify([
            {'id': s.id, 'lot_id': s.lot_id, 'status': s.status} for s in spots
        ])

    @app.route('/api/spots', methods=['POST'])
    @jwt_required()
    def create_spot():
        data = request.get_json()
        spot = ParkingSpot(**data)
        db.session.add(spot)
        db.session.commit()
        return jsonify({'message': 'Spot added', 'id': spot.id}), 201

    @app.route('/api/spots/<int:spot_id>', methods=['DELETE'])
    @jwt_required()
    def delete_spot(spot_id):
        spot = ParkingSpot.query.get_or_404(spot_id)
        db.session.delete(spot)
        db.session.commit()
        return jsonify({'message': 'Spot deleted'})


    # ---------- USER: RESERVE PARKING SPOT ----------
    @app.route('/api/reservations', methods=['POST'])
    @jwt_required()
    def create_reservation():
        data = request.get_json()
        current_user = get_jwt_identity()
        user = User.query.filter_by(username=current_user).first()

        reservation = Reservation(
            user_id=user.id,
            spot_id=data['spot_id'],
            start_time=datetime.fromisoformat(data['start_time']),
            end_time=datetime.fromisoformat(data['end_time']),
            cost=data['cost']
        )

        # update spot status
        spot = ParkingSpot.query.get(data['spot_id'])
        spot.status = 'B'  # B for Booked

        db.session.add(reservation)
        db.session.commit()
        return jsonify({'message': 'Reservation successful', 'id': reservation.id}), 201


    # ---------- USER: RELEASE PARKING SPOT ----------
    @app.route('/api/release', methods=['POST'])
    @jwt_required()
    def release_parking():
        data = request.get_json()
        reservation_id = data.get('reservation_id')

        reservation = Reservation.query.get_or_404(reservation_id)
        reservation.end_time = datetime.utcnow()

        spot = ParkingSpot.query.get(reservation.spot_id)
        spot.status = 'A'  # Available

        db.session.commit()
        return jsonify({'message': 'Parking spot released'})


    # ---------- USER: GET RESERVATION HISTORY ----------
    @app.route('/api/reservations', methods=['GET'])
    @jwt_required()
    def user_reservations():
        current_user = get_jwt_identity()
        user = User.query.filter_by(username=current_user).first()
        reservations = Reservation.query.filter_by(user_id=user.id).all()

        return jsonify([
            {
                'id': r.id,
                'spot_id': r.spot_id,
                'start_time': r.start_time.isoformat(),
                'end_time': r.end_time.isoformat() if r.end_time else None,
                'cost': r.cost
            } for r in reservations
        ])


    # ---------- SEARCH PARKING LOTS BY PIN OR ADDRESS ----------
    @app.route('/api/search', methods=['GET'])
    def search_lots():
        query = request.args.get('q')
        lots = ParkingLot.query.filter(
            (ParkingLot.address.ilike(f'%{query}%')) | (ParkingLot.pin_code.like(f'%{query}%'))
        ).all()
        return jsonify([
            {
                'id': lot.id,
                'location': lot.location,
                'address': lot.address,
                'pin_code': lot.pin_code,
                'price': lot.price
            } for lot in lots
        ])


    # ---------- SUMMARY: OCCUPIED VS AVAILABLE ----------
    @app.route('/api/summary', methods=['GET'])
    def parking_summary():
        total = ParkingSpot.query.count()
        occupied = ParkingSpot.query.filter_by(status='B').count()
        available = total - occupied
        return jsonify({
            'total': total,
            'occupied': occupied,
            'available': available
            
        })
