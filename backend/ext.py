from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from flask_jwt_extended import JWTManager
from flask_caching import Cache

db = SQLAlchemy()
mail = Mail()
jwt = JWTManager()
cache = Cache()
# backend/ext.py

