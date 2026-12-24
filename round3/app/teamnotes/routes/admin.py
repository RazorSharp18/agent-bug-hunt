"""Admin endpoints."""
from flask import Blueprint, jsonify

from ..auth import require_admin
from ..db import get_db
from ..jobs.digest import build_digest

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/users")
@require_admin
def list_users():
    rows = get_db().execute("SELECT id, email, role, plan FROM users ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.post("/users/<int:user_id>/role/<role>")
@require_admin
def set_role(user_id, role):
    if role not in ("member", "admin"):
        return jsonify(error="unknown role"), 400
    get_db().execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
    get_db().commit()
    return jsonify(id=user_id, role=role)


@bp.delete("/users/<int:user_id>")
def delete_user(user_id):
    db = get_db()
    db.execute("DELETE FROM notes WHERE owner_id = ?", (user_id,))
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    return jsonify(deleted=user_id)


@bp.get("/digest/<int:user_id>")
@require_admin
def preview_digest(user_id):
    return jsonify(build_digest(user_id))
