# rest-api-backend

A small but production-shaped **REST API backend built with Python and Flask**.
It demonstrates a clean application structure, JWT-based authentication with
hashed passwords, SQLite persistence, input validation, consistent JSON error
handling, and an automated test suite.

## Features

- 🔐 **Authentication** — register, login, password hashing (PBKDF2-SHA256), JWT access tokens
- 📦 **REST API** — JSON in, JSON out, proper HTTP status codes
- 🗃️ **SQLite** database via SQLAlchemy ORM
- ✅ **Validation & error handling** — friendly, consistent error responses
- 🧪 **Tests** — pytest suite covering auth and the API
- ⚙️ **12-factor config** — all secrets read from environment variables

## Project structure

```
rest-api-backend/
├── app/
│   ├── __init__.py        # Application factory (create_app)
│   ├── config.py          # Config classes read from environment variables
│   ├── extensions.py      # db + jwt extension instances
│   ├── models.py          # User and Item database models
│   ├── errors.py          # JSON error handlers + validation helpers
│   ├── auth/
│   │   └── routes.py      # /auth/register, /auth/login
│   └── api/
│       └── routes.py      # /api/profile, /api/items
├── tests/
│   ├── conftest.py        # Pytest fixtures (app, client, auth_headers)
│   └── test_api.py        # End-to-end tests
├── .env.example           # Sample environment variables
├── requirements.txt       # Python dependencies
├── pytest.ini             # Pytest configuration
└── run.py                 # Local dev entry point
```

## Setup

Requires **Python 3.10+**.

```bash
# 1. Clone and enter the project
git clone https://github.com/<your-username>/rest-api-backend.git
cd rest-api-backend

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your local .env from the template
cp .env.example .env
# then edit .env and set a strong SECRET_KEY
```

## Running locally

```bash
python run.py
```

The API starts on `http://localhost:5000`. The SQLite database file
(`app.db`) is created automatically on first run.

## Running the tests

```bash
pytest
```

The tests run against an in-memory database, so they never touch `app.db`.

## API documentation

Base URL: `http://localhost:5000`

All responses are JSON. Protected endpoints require an
`Authorization: Bearer <access_token>` header obtained from `/auth/login`.

| Method | Endpoint         | Auth | Description                       |
|--------|------------------|------|-----------------------------------|
| GET    | `/health`        | No   | Liveness check                    |
| POST   | `/auth/register` | No   | Create a new user                 |
| POST   | `/auth/login`    | No   | Log in, receive a JWT             |
| GET    | `/api/profile`   | Yes  | Get the current user's profile    |
| GET    | `/api/items`     | Yes  | List the current user's items     |
| POST   | `/api/items`     | Yes  | Create an item                    |

### `GET /health`

```bash
curl http://localhost:5000/health
```

```json
{ "status": "ok" }
```

### `POST /auth/register`

Request:

```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "email": "alice@example.com", "password": "password123"}'
```

Response `201 Created`:

```json
{
  "message": "User registered",
  "user": {
    "id": 1,
    "username": "alice",
    "email": "alice@example.com",
    "created_at": "2026-06-27T12:00:00"
  }
}
```

Validation errors return `400`; duplicate username/email returns `409`.

### `POST /auth/login`

Request:

```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "password123"}'
```

Response `200 OK`:

```json
{
  "access_token": "eyJhbGciOierf...",
  "user": { "id": 1, "username": "alice", "email": "alice@example.com", "created_at": "2026-06-27T12:00:00" }
}
```

Wrong credentials return `401 Unauthorized`.

### `GET /api/profile`

```bash
curl http://localhost:5000/api/profile \
  -H "Authorization: Bearer <access_token>"
```

Response `200 OK`:

```json
{ "user": { "id": 1, "username": "alice", "email": "alice@example.com", "created_at": "2026-06-27T12:00:00" } }
```

### `POST /api/items`

```bash
curl -X POST http://localhost:5000/api/items \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"name": "Notebook", "description": "Black, A5"}'
```

Response `201 Created`:

```json
{
  "message": "Item created",
  "item": { "id": 1, "name": "Notebook", "description": "Black, A5", "user_id": 1, "created_at": "2026-06-27T12:05:00" }
}
```

### `GET /api/items`

```bash
curl http://localhost:5000/api/items \
  -H "Authorization: Bearer <access_token>"
```

Response `200 OK`:

```json
{ "items": [ { "id": 1, "name": "Notebook", "description": "Black, A5", "user_id": 1, "created_at": "2026-06-27T12:05:00" } ] }
```

### Error format

Every error is returned as JSON in a consistent shape:

```json
{ "error": "Invalid email or password" }
```

## Production notes

- Don't use the built-in dev server in production. Run with a WSGI server:
  `gunicorn "app:create_app()"`
- Always set a strong, unique `SECRET_KEY` / `JWT_SECRET_KEY`.
- Swap SQLite for PostgreSQL by changing `DATABASE_URL`.

## License

MIT
