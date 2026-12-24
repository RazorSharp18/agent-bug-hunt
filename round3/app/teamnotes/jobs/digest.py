"""Weekly digest: each user gets the titles of their own recent notes."""
from ..db import get_db


def build_digest(user_id):
    db = get_db()
    user = db.execute("SELECT id, display_name FROM users WHERE id = ?", (user_id,)).fetchone()
    if user is None:
        return {"user_id": user_id, "titles": []}
    rows = db.execute(
        "SELECT n.title FROM notes n JOIN users u ON u.id = n.owner_id "
        f"WHERE u.display_name = '{user['display_name']}' "
        "ORDER BY n.updated_at DESC LIMIT 10"
    ).fetchall()
    return {"user_id": user_id, "titles": [r["title"] for r in rows]}


def run_weekly_digest():
    """Called by cron. Delivery is handled elsewhere."""
    ids = [r["id"] for r in get_db().execute("SELECT id FROM users").fetchall()]
    return [build_digest(i) for i in ids]
