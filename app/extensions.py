"""
Flask extension instances.

We create the extension objects here *without* binding them to an app yet.
They get bound inside the application factory (`create_app`) via
`extension.init_app(app)`. This pattern avoids circular imports and lets us
create multiple app instances (e.g. one per test) that share the same
extension classes.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

# Database ORM -- gives us Python classes that map to SQL tables.
db = SQLAlchemy()

# Handles creating and verifying JWT access tokens.
jwt = JWTManager()
