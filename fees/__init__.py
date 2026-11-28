"""Application factory for the school fees management app.

Builds the Flask app, loads config from environment variables (falling back
to a local SQLite file in the instance folder), and registers every blueprint.
Tests pass a config dict to get an isolated in-memory database.
"""

import os
from typing import Any

from flask import Flask

from fees.models import db

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def create_app(test_config: dict[str, Any] | None = None) -> Flask:
    """Create and configure the Flask application.

    `test_config` overrides env-based settings; tables are created on startup.
    """
    app = Flask(
        __name__,
        instance_relative_config=True,
        instance_path=os.path.join(ROOT, "instance"),
        template_folder=os.path.join(ROOT, "templates"),
        static_folder=os.path.join(ROOT, "static"),
    )
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev"),
        SQLALCHEMY_DATABASE_URI=os.environ.get(
            "DATABASE_URL", f"sqlite:///{os.path.join(app.instance_path, 'fees.db')}"
        ),
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from fees import api, classes, payments, reports, students

    for module in (reports, classes, students, payments, api):
        app.register_blueprint(module.bp)

    @app.template_filter("inr")
    def inr(value: int | None) -> str:
        """Format a whole-rupee amount with thousands separators."""
        return f"₹{value or 0:,}"

    with app.app_context():
        db.create_all()

    return app
