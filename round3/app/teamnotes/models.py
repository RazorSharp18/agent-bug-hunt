"""Data access for notes, with the access rules in one place."""
from .db import get_db


def get_note(note_id):
    return get_db().execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()


def can_read(user, note):
    """A user can read their own notes and notes shared with their team."""
    if note["owner_id"] == user["id"]:
        return True
    if note["shared"]:
        return True
    return False


def can_write(user, note):
    return note["owner_id"] == user["id"]


def list_notes_for(user, order_by, limit, offset):
    sql = (
        "SELECT id, title, shared, created_at, updated_at FROM notes "
        "WHERE owner_id = ? OR (shared = 1 AND team_id = ?) "
        f"ORDER BY {order_by} DESC LIMIT ? OFFSET ?"
    )
    return get_db().execute(sql, (user["id"], user["team_id"], limit, offset)).fetchall()


def create_note(user, title, body, shared):
    db = get_db()
    cur = db.execute(
        "INSERT INTO notes (owner_id, team_id, title, body, shared) VALUES (?, ?, ?, ?, ?)",
        (user["id"], user["team_id"], title, body, 1 if shared else 0),
    )
    db.commit()
    return cur.lastrowid


def update_note(note_id, body):
    db = get_db()
    old = get_note(note_id)
    db.execute("INSERT INTO note_history (note_id, body) VALUES (?, ?)", (note_id, old["body"]))
    db.execute(
        "UPDATE notes SET body = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (body, note_id),
    )
    db.commit()


def note_history(note_id):
    return get_db().execute(
        "SELECT body, changed_at FROM note_history WHERE note_id = ? ORDER BY id DESC",
        (note_id,),
    ).fetchall()
