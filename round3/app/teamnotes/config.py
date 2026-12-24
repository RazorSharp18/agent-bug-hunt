"""Configuration for TeamNotes.

Values come from environment variables so the same code runs in
development, CI and production.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "..", "teamnotes.db"))
    EXPORT_DIR = os.environ.get("EXPORT_DIR", os.path.join(BASE_DIR, "..", "exports"))
    ATTACHMENT_DIR = os.environ.get(
        "ATTACHMENT_DIR", os.path.join(BASE_DIR, "..", "attachments")
    )
    DEBUG = os.environ.get("TEAMNOTES_DEBUG", "1") == "1"
    HOST = os.environ.get("TEAMNOTES_HOST", "0.0.0.0")
    PORT = int(os.environ.get("TEAMNOTES_PORT", "5000"))

    # Avatars are only fetched from these hosts.
    AVATAR_HOSTS = {"www.gravatar.com", "avatars.githubusercontent.com"}

    PLANS = {"free": 0, "pro": 12, "team": 49}
    PAGE_SIZE = 20
    SIGNUP_RATE_LIMIT = 5
