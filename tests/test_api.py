"""
End-to-end tests for the API.

Each test uses the `client` fixture to send real HTTP requests through the
Flask test client and asserts on the JSON response and status code.
"""


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_register_success(client):
    res = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "password123"},
    )
    assert res.status_code == 201
    assert res.get_json()["user"]["username"] == "bob"


def test_register_missing_fields(client):
    res = client.post("/auth/register", json={"username": "bob"})
    assert res.status_code == 400
    assert "Missing required field" in res.get_json()["error"]


def test_register_short_password(client):
    res = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "short"},
    )
    assert res.status_code == 400


def test_register_duplicate_email(client):
    payload = {"username": "carol", "email": "carol@example.com", "password": "password123"}
    client.post("/auth/register", json=payload)
    res = client.post(
        "/auth/register",
        json={"username": "carol2", "email": "carol@example.com", "password": "password123"},
    )
    assert res.status_code == 409


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={"username": "dave", "email": "dave@example.com", "password": "password123"},
    )
    res = client.post(
        "/auth/login",
        json={"email": "dave@example.com", "password": "wrongpassword"},
    )
    assert res.status_code == 401


def test_profile_requires_auth(client):
    res = client.get("/api/profile")
    assert res.status_code == 401


def test_profile_with_auth(client, auth_headers):
    res = client.get("/api/profile", headers=auth_headers)
    assert res.status_code == 200
    assert res.get_json()["user"]["username"] == "alice"


def test_create_and_list_items(client, auth_headers):
    create = client.post(
        "/api/items",
        json={"name": "Notebook", "description": "Black, A5"},
        headers=auth_headers,
    )
    assert create.status_code == 201
    assert create.get_json()["item"]["name"] == "Notebook"

    listing = client.get("/api/items", headers=auth_headers)
    assert listing.status_code == 200
    items = listing.get_json()["items"]
    assert len(items) == 1
    assert items[0]["name"] == "Notebook"


def test_create_item_validation(client, auth_headers):
    res = client.post("/api/items", json={}, headers=auth_headers)
    assert res.status_code == 400
