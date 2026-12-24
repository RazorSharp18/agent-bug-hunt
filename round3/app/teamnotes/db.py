"""SQLite helpers and schema."""
import secrets
import sqlite3

from flask import current_app, g

from .security import hash_password

SCHEMA = """
CREATE TABLE IF NOT EXISTS teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    api_token TEXT UNIQUE NOT NULL,
    role TEXT NOT NULL DEFAULT 'member',
    team_id INTEGER NOT NULL DEFAULT 1,
    display_name TEXT NOT NULL DEFAULT '',
    plan TEXT NOT NULL DEFAULT 'free',
    monthly_price INTEGER NOT NULL DEFAULT 0,
    reset_token TEXT
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    shared INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS note_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    note_id INTEGER NOT NULL,
    body TEXT NOT NULL,
    changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DB_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    if db.execute("SELECT COUNT(*) FROM teams").fetchone()[0] == 0:
        db.execute("INSERT INTO teams (name) VALUES ('Default')")
    db.commit()


def create_user(email, password, display_name="", team_id=1, role="member"):
    """Create a user and return its id. Used by signup and by seed scripts."""
    db = get_db()
    cur = db.execute(
        "INSERT INTO users (email, password_hash, api_token, role, team_id, display_name)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (email, hash_password(password), secrets.token_hex(24), role, team_id, display_name),
    )
    db.commit()
    return cur.lastrowid
