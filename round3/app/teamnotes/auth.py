"""Authentication and authorization decorators."""
import functools

from flask import g, jsonify, request

from .db import get_db


def current_user():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header[len("Bearer "):].strip()
    if not token:
        return None
    return get_db().execute("SELECT * FROM users WHERE api_token = ?", (token,)).fetchone()


def login_required(view):
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None:
            return jsonify(error="login required"), 401
        g.user = user
        return view(*args, **kwargs)

    return wrapped


def require_admin(view):
    """Must be applied on top of login_required."""

    @functools.wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if g.user["role"] != "admin":
            return jsonify(error="admin only"), 403
        return view(*args, **kwargs)

    return wrapped
