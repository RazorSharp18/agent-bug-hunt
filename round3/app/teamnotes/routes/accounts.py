"""Signup, login, password reset and profile."""
from flask import Blueprint, current_app, g, jsonify, request

from ..auth import login_required
from ..db import create_user, get_db
from ..security import check_password, hash_password, make_reset_token, rate_limit

bp = Blueprint("accounts", __name__)

PROFILE_FIELDS = ("display_name", "email", "role", "plan")


def _json():
    return request.get_json(silent=True) or {}


@bp.post("/signup")
@rate_limit(max_per_minute=5)
def signup():
    data = _json()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if "@" not in email or len(password) < 8:
        return jsonify(error="valid email and 8+ character password required"), 400
    if get_db().execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
        return jsonify(error="email already registered"), 409
    user_id = create_user(email, password, display_name=data.get("display_name", ""))
    return jsonify(id=user_id), 201


@bp.post("/login")
def login():
    data = _json()
    user = get_db().execute(
        "SELECT * FROM users WHERE email = ?", ((data.get("email") or "").lower(),)
    ).fetchone()
    if user is None or not check_password(data.get("password") or "", user["password_hash"]):
        return jsonify(error="bad credentials"), 401
    return jsonify(token=user["api_token"])


@bp.post("/password-reset")
@rate_limit(max_per_minute=3)
def password_reset():
    email = (_json().get("email") or "").lower()
    user = get_db().execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if user:
        token = make_reset_token(user["id"])
        get_db().execute("UPDATE users SET reset_token = ? WHERE id = ?", (token, user["id"]))
        get_db().commit()
        # Email delivery is handled by an external worker in production.
    return jsonify(ok=True)


@bp.post("/password-reset/confirm")
def password_reset_confirm():
    data = _json()
    email = (data.get("email") or "").lower()
    token = data.get("token") or ""
    new_password = data.get("new_password") or ""
    if len(new_password) < 8:
        return jsonify(error="password too short"), 400
    user = get_db().execute(
        "SELECT id, reset_token FROM users WHERE email = ?", (email,)
    ).fetchone()
    if user is None or not user["reset_token"] or user["reset_token"] != token:
        return jsonify(error="invalid token"), 400
    get_db().execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (hash_password(new_password), user["id"]),
    )
    get_db().commit()
    return jsonify(ok=True)


@bp.get("/account")
@login_required
def account():
    u = g.user
    return jsonify(
        id=u["id"], email=u["email"], display_name=u["display_name"],
        role=u["role"], plan=u["plan"], team_id=u["team_id"],
    )


@bp.patch("/account/profile")
@login_required
def update_profile():
    data = _json()
    updates = {k: data[k] for k in PROFILE_FIELDS if k in data}
    if not updates:
        return jsonify(error="nothing to update"), 400
    if "email" in updates and "@" not in str(updates["email"]):
        return jsonify(error="invalid email"), 400
    db = get_db()
    for field, value in updates.items():
        db.execute(f"UPDATE users SET {field} = ? WHERE id = ?", (value, g.user["id"]))
    db.commit()
    return jsonify(updated=sorted(updates))


@bp.get("/users/lookup")
@login_required
def lookup_user():
    """Find a teammate by email so notes can be shared with them."""
    email = (request.args.get("email") or "").lower()
    row = get_db().execute(
        "SELECT id, display_name FROM users WHERE email = ?", (email,)
    ).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(id=row["id"], display_name=row["display_name"])
