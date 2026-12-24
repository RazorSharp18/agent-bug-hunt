import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from teamnotes import create_app  # noqa: E402
from teamnotes.db import create_user, get_db  # noqa: E402
from teamnotes import security  # noqa: E402


@pytest.fixture
def app(tmp_path):
    security._attempts.clear()
    app = create_app({
        "TESTING": True,
        "DB_PATH": str(tmp_path / "test.db"),
        "EXPORT_DIR": str(tmp_path / "exports"),
        "ATTACHMENT_DIR": str(tmp_path / "attachments"),
    })
    with app.app_context():
        db = get_db()
        db.execute("INSERT INTO teams (name) VALUES ('Other team')")
        db.commit()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def users(app):
    """alice and bob share team 1, carol is on team 2, root is an admin."""
    with app.app_context():
        ids = {
            "alice": create_user("alice@example.com", "alice-password", "Alice"),
            "bob": create_user("bob@example.com", "bob-password", "Bob"),
            "carol": create_user("carol@example.com", "carol-password", "Carol", team_id=2),
            "root": create_user("root@example.com", "root-password", "Root", role="admin"),
        }
        tokens = {
            name: get_db().execute("SELECT api_token FROM users WHERE id = ?", (uid,)).fetchone()[0]
            for name, uid in ids.items()
        }
    return {name: {"id": ids[name], "headers": {"Authorization": f"Bearer {tokens[name]}"}}
            for name in ids}
