"""
CARA Template — Flask application factory.

This file is intentionally minimal. All initialization is in core.py.
Modify core.py to add startup logic, scheduler jobs, or middleware.
"""

import logging
import os
import secrets
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


def create_app() -> Flask:
    flask_app = Flask(__name__)

    database_url = os.environ.get("DATABASE_URL", "").strip()
    is_production = bool(database_url) and os.environ.get("FLASK_ENV") != "development"

    secret_key = os.environ.get("SESSION_SECRET", "").strip()
    if not secret_key:
        if is_production:
            raise ValueError("SESSION_SECRET environment variable must be set in production")
        secret_key = secrets.token_hex(32)
        logger.warning(
            "SESSION_SECRET not set — using an ephemeral development secret. "
            "Set SESSION_SECRET in .env before deploying to production."
        )
    flask_app.secret_key = secret_key

    if not database_url:
        # Zero-config local quickstart: fall back to a local SQLite database
        # so ``python main.py`` runs immediately without PostgreSQL setup.
        database_url = "sqlite:///cara_local.db"
        logger.info("DATABASE_URL not set — using local SQLite database (cara_local.db)")
    elif database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)

    flask_app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    if database_url.startswith("sqlite"):
        flask_app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"poolclass": NullPool}
    else:
        flask_app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
            "poolclass": NullPool,
            "connect_args": {"connect_timeout": 10},
        }
    flask_app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(flask_app)

    with flask_app.app_context():
        import models  # noqa: F401
        db.create_all()

        from core import initialize_app
        initialize_app(flask_app)

        from routes import register_routes
        register_routes(flask_app)

    return flask_app


app = create_app()
