"""
Database models.

Each class here is an SQLAlchemy model -- a Python representation of a table.
The `db` object (from extensions.py) provides the column types and the base
class. Passwords are never stored in plain text: we keep only a one-way hash.
"""
from datetime import datetime, timezone

from werkzeug.security import generate_password_hash, check_password_hash

from .extensions import db


def _utcnow() -> datetime:
    """Timezone-aware UTC timestamp (avoids the deprecated datetime.utcnow)."""
    return datetime.now(timezone.utc)


class User(db.Model):
    """A registered user of the API."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    # Stores the *hash* of the password, not the password itself.
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=_utcnow)

    # One user can own many items. `backref` adds `item.owner` automatically.
    items = db.relationship(
        "Item", backref="owner", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password: str) -> None:
        """Hash the given plain-text password and store the hash."""
        # generate_password_hash uses PBKDF2-SHA256 with a random salt.
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Return True if the plain-text password matches the stored hash."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        """Serialize the user to a JSON-friendly dict (no password!)."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Item(db.Model):
    """An example resource owned by a user."""

    __tablename__ = "items"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=_utcnow)

    def to_dict(self) -> dict:
        """Serialize the item to a JSON-friendly dict."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
