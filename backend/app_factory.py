# app_factory.py
from flask import Flask
from flask_cors import CORS
from config import Config
from ext import db, mail, jwt, cache  # ✅ import cache

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # ✅ Add Redis cache config here
    app.config['CACHE_TYPE'] = 'RedisCache'
    app.config['CACHE_REDIS_HOST'] = 'localhost'
    app.config['CACHE_REDIS_PORT'] = 6379
    app.config['CACHE_REDIS_DB'] = 0
    app.config['CACHE_DEFAULT_TIMEOUT'] = 60  # seconds

    # Init extensions
    CORS(app, supports_credentials=True)
    db.init_app(app)
    mail.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)  # ✅ initialize cache

    # Register Blueprints
    from routes.user import user_bp
    from auth import auth_bp
    from routes.admin import admin_bp
    from routes.test_routes import test_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(test_bp)

    @app.route('/')
    def index():
        return "🚗 Vehicle App Running!"

    return app
