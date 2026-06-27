"""
Application factory.

`create_app` builds and returns a configured Flask app. Using a factory
(instead of a module-level `app = Flask(__name__)`) makes the app easy to
configure differently for tests and to import without side effects.
"""
from flask import Flask, jsonify

from .config import Config
from .extensions import db, jwt
from .errors import register_error_handlers


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Bind extensions to this specific app instance.
    db.init_app(app)
    jwt.init_app(app)

    # Register JSON error handlers (404, 401, custom APIError, etc.).
    register_error_handlers(app)

    # Make JWT failures use the same {"error": ...} shape as everything else.
    @jwt.unauthorized_loader
    def _missing_token(reason):
        return jsonify({"error": "Missing or invalid Authorization header"}), 401

    @jwt.invalid_token_loader
    def _invalid_token(reason):
        return jsonify({"error": "Invalid token"}), 401

    @jwt.expired_token_loader
    def _expired_token(header, payload):
        return jsonify({"error": "Token has expired"}), 401

    # --- Routes ---------------------------------------------------------
    from .auth.routes import auth_bp
    from .api.routes import api_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(api_bp, url_prefix="/api")

    @app.route("/health", methods=["GET"])
    def health():
        """Simple liveness probe -- handy for uptime checks and load balancers."""
        return jsonify({"status": "ok"}), 200

    @app.route("/", methods=["GET"])
    def index():
        """Serve the demo single-page front-end (static/index.html)."""
        return app.send_static_file("index.html")

    # Create database tables on first startup if they don't exist yet.
    with app.app_context():
        db.create_all()

    return app
