"""
Pytest fixtures shared by all tests.

A "fixture" is reusable setup code. Here we build a fresh app backed by an
in-memory database and expose Flask's test client, which lets us make fake
HTTP requests without running a real server.
"""
import pytest

from app import create_app
from app.config import TestingConfig
from app.extensions import db


@pytest.fixture()
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    """An HTTP test client for sending requests to the app."""
    return app.test_client()


@pytest.fixture()
def auth_headers(client):
    """Register + log in a user and return ready-to-use auth headers."""
    client.post(
        "/auth/register",
        json={"username": "alice", "email": "alice@example.com", "password": "password123"},
    )
    res = client.post(
        "/auth/login",
        json={"email": "alice@example.com", "password": "password123"},
    )
    token = res.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
