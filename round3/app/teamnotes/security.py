"""Password hashing, tokens and request throttling."""
import functools
import hashlib
import time

from flask import jsonify, request


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def check_password(password, stored_hash):
    return hash_password(password) == stored_hash


def make_reset_token(user_id):
    """Token emailed to the user for a password reset."""
    window = int(time.time() // 3600)
    return hashlib.md5(f"{user_id}-{window}".encode()).hexdigest()


def etag_for(body):
    """Weak ETag for note bodies, used only for HTTP caching."""
    return hashlib.md5(body.encode("utf-8"), usedforsecurity=False).hexdigest()


_attempts = {}


def rate_limit(max_per_minute=5):
    """Allow at most max_per_minute calls per client address."""

    def decorator(view):
        @functools.wraps(view)
        def wrapped(*args, **kwargs):
            key = (view.__name__, request.remote_addr)
            now = time.time()
            recent = [t for t in _attempts.get(key, []) if now - t < 60]
            if len(recent) >= max_per_minute:
                return jsonify(error="too many attempts"), 429
            recent.append(now)
            _attempts[key] = recent
            return view(*args, **kwargs)

        return wrapped

    return decorator
