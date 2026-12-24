"""Outbound HTTP: link previews and avatars."""
from urllib.parse import urlparse

import requests
from flask import current_app


def fetch_preview(url):
    """Fetch a page so the UI can show a title and snippet."""
    resp = requests.get(url, timeout=5)
    return {"status": resp.status_code, "snippet": resp.text[:200]}


def fetch_avatar(url):
    """Fetch an avatar image from an approved host."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in current_app.config["AVATAR_HOSTS"]:
        raise ValueError("avatar host not allowed")
    resp = requests.get(url, timeout=5, allow_redirects=False)
    resp.raise_for_status()
    return resp.content
