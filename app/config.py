"""
Configuration objects for the Flask application.

Everything that might change between environments (development, testing,
production) lives here and is read from environment variables so that no
secret is ever hard-coded into the source. See `.env.example` for the
variables you can set.
"""
import os
from datetime import timedelta


class Config:
    """Base configuration shared by every environment."""

    # Secret used by Flask to sign session cookies and by JWT to sign tokens.
    # NEVER ship the default to production -- set it in your .env file.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", SECRET_KEY)

    # How long an access token stays valid before the user must log in again.
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        hours=int(os.environ.get("JWT_EXPIRES_HOURS", "1"))
    )

    # SQLAlchemy database location. Defaults to a local SQLite file.
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///app.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestingConfig(Config):
    """Configuration used by the automated test suite."""

    TESTING = True
    # In-memory database: fast and wiped clean between test runs.
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-secret-key-that-is-at-least-32-bytes-long"
