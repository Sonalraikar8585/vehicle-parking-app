# backend/models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from ext import db



class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(200))
    reservations = db.relationship('Reservation', backref='user')

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), default='admin')
    password = db.Column(db.String(200))

class ParkingLot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    price = db.Column(db.Float)
    address = db.Column(db.String(200))
    pincode = db.Column(db.String(10))
    number_of_spots = db.Column(db.Integer)
    spots = db.relationship('ParkingSpot', backref='lot', cascade="all, delete")

class ParkingSpot(db.Model):
    
    id = db.Column(db.Integer, primary_key=True)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'))
    status = db.Column(db.String(1))  # 'A' or 'O'
  # A - available, O - occupied
    reservations = db.relationship('Reservation', backref='spot')

class Reservation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'))
    parking_time = db.Column(db.DateTime, default=datetime.utcnow)
    leaving_time = db.Column(db.DateTime)
    cost = db.Column(db.Float)
