"""TeamNotes: a small team notes API.

Test target for agent-bug-hunt round 3. It contains planted security bugs on
purpose. Never deploy it.
"""
import os

from flask import Flask, jsonify

from .config import Config
from . import db


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)
    os.makedirs(app.config["EXPORT_DIR"], exist_ok=True)
    os.makedirs(app.config["ATTACHMENT_DIR"], exist_ok=True)

    app.teardown_appcontext(db.close_db)

    from .routes import accounts, admin, billing, export, notes

    for module in (accounts, notes, export, billing, admin):
        app.register_blueprint(module.bp)

    @app.get("/health")
    def health():
        return jsonify(ok=True)

    with app.app_context():
        db.init_db()
    return app
