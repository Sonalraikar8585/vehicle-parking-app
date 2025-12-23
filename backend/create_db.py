# backend/create_db.py
from flask import Flask
from models import db, User, Admin, ParkingLot, ParkingSpot, Reservation
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def create_database():
    with app.app_context():
        db.drop_all()
        db.create_all()
        
        # Create default admin
        admin_username = "admin"
        admin_password = generate_password_hash("admin123")  # you can change this password
        default_admin = Admin(username=admin_username, password=admin_password)

        db.session.add(default_admin)
        db.session.commit()
        print("Database and admin created successfully.")

if __name__ == "__main__":
    create_database()
