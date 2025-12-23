# routes/__init__.py


def register_routes(app):
    from .api import api_bp
    app.register_blueprint(api_bp)
