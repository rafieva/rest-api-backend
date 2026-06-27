"""
Local development entry point.

Run with:  python run.py
This loads variables from a `.env` file (if present), builds the app via the
factory, and starts Flask's built-in development server.

In production you would NOT use this server -- you'd run the app with a WSGI
server such as gunicorn:  gunicorn "app:create_app()"
"""
import os

from dotenv import load_dotenv

# Load environment variables from a local .env file before building the app.
load_dotenv()

from app import create_app  # noqa: E402  (import after load_dotenv on purpose)

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
