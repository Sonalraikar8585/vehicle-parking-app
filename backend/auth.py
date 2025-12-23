# backend/auth.py

from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Admin
from flask_jwt_extended import create_access_token

auth_bp = Blueprint('auth', __name__)

# -----------------------
# User Registration
# -----------------------
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "Missing fields"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 400

    hashed_password = generate_password_hash(password)
    new_user = User(username=username, email=email, password=hashed_password)

    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User registered successfully"}), 201

# -----------------------
# User Login
# -----------------------
# User Login
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()

    if user and check_password_hash(user.password, password):
        token = create_access_token(
    identity=str(user.id),  # identity must be a string or int
    additional_claims={"role": "user"}  # optional: add role here
)

        
        return jsonify({"token": token, "role": "user"}), 200

    return jsonify({"error": "Invalid credentials"}), 401

# Admin Login
@auth_bp.route('/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    admin = Admin.query.filter_by(username=username).first()

    if admin and check_password_hash(admin.password, password):
        access_token = create_access_token(
            identity=str(admin.id),  # ✅ Convert to string
            additional_claims={"role": "admin"}
        )
        return jsonify({"token": access_token, "role": "admin"}), 200

    return jsonify({"error": "Invalid admin credentials"}), 401
