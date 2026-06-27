"""
Protected API routes: profile and items.

Every route here requires a valid JWT (enforced by @jwt_required). The
current user's id is read from the token, so a client can only ever see and
create *their own* items.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..extensions import db
from ..models import User, Item
from ..errors import APIError, require_fields

api_bp = Blueprint("api", __name__)


def _current_user() -> User:
    """Load the User referenced by the JWT, or 401 if it no longer exists."""
    user_id = get_jwt_identity()
    user = db.session.get(User, int(user_id))
    if user is None:
        raise APIError("User no longer exists", 401)
    return user


@api_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    """Return the authenticated user's profile."""
    return jsonify({"user": _current_user().to_dict()}), 200


@api_bp.route("/items", methods=["GET"])
@jwt_required()
def list_items():
    """List all items owned by the authenticated user."""
    user = _current_user()
    items = Item.query.filter_by(user_id=user.id).order_by(Item.id).all()
    return jsonify({"items": [item.to_dict() for item in items]}), 200


@api_bp.route("/items", methods=["POST"])
@jwt_required()
def create_item():
    """Create a new item owned by the authenticated user."""
    user = _current_user()
    data = request.get_json(silent=True)
    require_fields(data, ["name"])

    item = Item(
        name=data["name"].strip(),
        description=(data.get("description") or "").strip() or None,
        user_id=user.id,
    )
    db.session.add(item)
    db.session.commit()
    return jsonify({"message": "Item created", "item": item.to_dict()}), 201
