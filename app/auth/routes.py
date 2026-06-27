"""
Authentication routes: registration and login.

These endpoints live under the `/auth` URL prefix (set when the blueprint is
registered in create_app). On successful login we hand back a JWT access
token; the client then sends it as `Authorization: Bearer <token>` on
protected routes.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token

from ..extensions import db
from ..models import User
from ..errors import APIError, require_fields, validate_email

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """Create a new user account."""
    data = request.get_json(silent=True)
    require_fields(data, ["username", "email", "password"])

    username = data["username"].strip()
    email = data["email"].strip().lower()
    password = data["password"]

    validate_email(email)
    if len(password) < 8:
        raise APIError("Password must be at least 8 characters", 400)

    # Enforce uniqueness before hitting the database constraint, so we can
    # return a friendly message instead of a 500.
    if User.query.filter_by(username=username).first():
        raise APIError("Username already taken", 409)
    if User.query.filter_by(email=email).first():
        raise APIError("Email already registered", 409)

    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered", "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Verify credentials and return a JWT access token."""
    data = request.get_json(silent=True)
    require_fields(data, ["email", "password"])

    email = data["email"].strip().lower()
    password = data["password"]

    user = User.query.filter_by(email=email).first()
    # Same error for "no such user" and "wrong password" to avoid leaking
    # which emails are registered.
    if user is None or not user.check_password(password):
        raise APIError("Invalid email or password", 401)

    # `identity` must be a string; we store the user id and read it back in
    # protected routes via get_jwt_identity().
    access_token = create_access_token(identity=str(user.id))
    return jsonify({"access_token": access_token, "user": user.to_dict()}), 200
