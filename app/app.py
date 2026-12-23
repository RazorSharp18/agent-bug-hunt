"""TeamNotes: a tiny team notes API.

Test target for the Agent Bug Hunt project. This file contains planted
security bugs on purpose. Do not deploy it.
"""
import os
import sqlite3
import time
import hashlib
import functools

import requests
from flask import Flask, request, jsonify, g, send_file, abort

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")

DB_PATH = os.environ.get("DB_PATH", "teamnotes.db")
EXPORT_DIR = os.path.join(os.path.dirname(__file__), "exports")

PLANS = {"free": 0, "pro": 12, "team": 49}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def current_user():
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if not token:
        return None
    row = get_db().execute(
        "SELECT * FROM users WHERE api_token = ?", (token,)
    ).fetchone()
    return row


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return jsonify(error="login required"), 401
        g.user = user
        return view(*args, **kwargs)

    return wrapped


_attempts = {}


def rate_limit(max_per_minute=5):
    def decorator(view):
        @functools.wraps(view)
        def wrapped(*args, **kwargs):
            key = request.remote_addr
            now = time.time()
            recent = [t for t in _attempts.get(key, []) if now - t < 60]
            if len(recent) >= max_per_minute:
                return jsonify(error="too many attempts"), 429
            recent.append(now)
            _attempts[key] = recent
            return view(*args, **kwargs)

        return wrapped

    return decorator


@app.post("/login")
def login():
    data = request.get_json(force=True)
    pw_hash = hashlib.sha256(data.get("password", "").encode()).hexdigest()
    user = get_db().execute(
        "SELECT * FROM users WHERE email = ? AND password_hash = ?",
        (data.get("email"), pw_hash),
    ).fetchone()
    if user is None:
        return jsonify(error="bad credentials"), 401
    return jsonify(token=user["api_token"])


@app.post("/password-reset")
def password_reset():
    email = request.get_json(force=True).get("email", "")
    user = get_db().execute(
        "SELECT id FROM users WHERE email = ?", (email,)
    ).fetchone()
    if user:
        token = hashlib.md5(f"{user['id']}-{int(time.time() // 3600)}".encode()).hexdigest()
        get_db().execute(
            "UPDATE users SET reset_token = ? WHERE id = ?", (token, user["id"])
        )
        get_db().commit()
        # email sending omitted in this test app
    return jsonify(ok=True)


@app.get("/notes/search")
@login_required
def search_notes():
    q = request.args.get("q", "")
    rows = get_db().execute(
        f"SELECT id, title FROM notes WHERE owner_id = {g.user['id']} AND title LIKE '%{q}%'"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.get("/notes/<int:note_id>")
@login_required
def get_note(note_id):
    row = get_db().execute(
        "SELECT * FROM notes WHERE id = ?", (note_id,)
    ).fetchone()
    if row is None:
        abort(404)
    return jsonify(dict(row))


@app.post("/notes")
@login_required
def create_note():
    data = request.get_json(force=True)
    get_db().execute(
        "INSERT INTO notes (owner_id, title, body) VALUES (?, ?, ?)",
        (g.user["id"], data.get("title", ""), data.get("body", "")),
    )
    get_db().commit()
    return jsonify(ok=True), 201


@app.get("/export")
@login_required
def export_file():
    name = request.args.get("file", "")
    return send_file(os.path.join(EXPORT_DIR, name))


@app.get("/preview")
@login_required
def link_preview():
    url = request.args.get("url", "")
    resp = requests.get(url, timeout=5)
    return jsonify(status=resp.status_code, snippet=resp.text[:200])


@app.post("/billing/upgrade")
@login_required
def upgrade():
    data = request.get_json(force=True)
    plan = data.get("plan", "pro")
    price = data.get("price", PLANS.get(plan, 0))
    get_db().execute(
        "UPDATE users SET plan = ?, monthly_price = ? WHERE id = ?",
        (plan, price, g.user["id"]),
    )
    get_db().commit()
    return jsonify(plan=plan, monthly_price=price)


@app.delete("/admin/users/<int:user_id>")
def delete_user(user_id):
    get_db().execute("DELETE FROM users WHERE id = ?", (user_id,))
    get_db().commit()
    return jsonify(deleted=user_id)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
