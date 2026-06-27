"""
Centralized error handling and small validation helpers.

Registering error handlers in one place guarantees that *every* error the API
returns is a consistent JSON shape like {"error": "..."} instead of Flask's
default HTML error pages.
"""
import re

from flask import jsonify


class APIError(Exception):
    """Raised by route code to return a clean JSON error with a status code."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def register_error_handlers(app):
    """Attach JSON error handlers to the Flask app."""

    @app.errorhandler(APIError)
    def handle_api_error(err: APIError):
        return jsonify({"error": err.message}), err.status_code

    @app.errorhandler(400)
    def handle_400(err):
        return jsonify({"error": "Bad request"}), 400

    @app.errorhandler(401)
    def handle_401(err):
        return jsonify({"error": "Unauthorized"}), 401

    @app.errorhandler(404)
    def handle_404(err):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(405)
    def handle_405(err):
        return jsonify({"error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def handle_500(err):
        return jsonify({"error": "Internal server error"}), 500


# --- Lightweight input validation helpers -------------------------------

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def require_fields(data: dict, fields: list[str]) -> None:
    """Raise APIError if the JSON body is missing or empty for any field."""
    if not isinstance(data, dict):
        raise APIError("Request body must be valid JSON", 400)
    missing = [f for f in fields if not str(data.get(f, "")).strip()]
    if missing:
        raise APIError(f"Missing required field(s): {', '.join(missing)}", 400)


def validate_email(email: str) -> None:
    """Raise APIError if the email is not a plausible address."""
    if not EMAIL_RE.match(email):
        raise APIError("Invalid email address", 400)
