"""Note CRUD, search and link previews."""
from flask import Blueprint, abort, current_app, g, jsonify, request

from .. import models
from ..auth import login_required
from ..db import get_db
from ..security import etag_for
from ..services.preview import fetch_preview

bp = Blueprint("notes", __name__)

SORTABLE = {"created_at", "updated_at", "title"}


@bp.get("/notes")
@login_required
def list_notes():
    order = request.args.get("sort", "created_at")
    if order not in SORTABLE:
        order = "created_at"
    page = max(request.args.get("page", 1, type=int), 1)
    size = current_app.config["PAGE_SIZE"]
    rows = models.list_notes_for(g.user, order, size, (page - 1) * size)
    return jsonify([dict(r) for r in rows])


@bp.post("/notes")
@login_required
def create_note():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title required"), 400
    note_id = models.create_note(g.user, title, data.get("body", ""), bool(data.get("shared")))
    return jsonify(id=note_id), 201


@bp.get("/notes/<int:note_id>")
@login_required
def get_note(note_id):
    note = models.get_note(note_id)
    if note is None or not models.can_read(g.user, note):
        abort(404)
    resp = jsonify(dict(note))
    resp.headers["ETag"] = etag_for(note["body"])
    return resp


@bp.put("/notes/<int:note_id>")
@login_required
def update_note(note_id):
    note = models.get_note(note_id)
    if note is None or not models.can_write(g.user, note):
        abort(404)
    body = (request.get_json(silent=True) or {}).get("body", "")
    models.update_note(note_id, body)
    return jsonify(ok=True)


@bp.get("/notes/<int:note_id>/history")
@login_required
def history(note_id):
    if models.get_note(note_id) is None:
        abort(404)
    return jsonify([dict(r) for r in models.note_history(note_id)])


@bp.get("/notes/search")
@login_required
def search_notes():
    q = request.args.get("q", "")
    rows = get_db().execute(
        "SELECT id, title FROM notes "
        f"WHERE owner_id = {int(g.user['id'])} AND title LIKE '%{q}%'"
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/preview")
@login_required
def link_preview():
    url = request.args.get("url", "")
    if not url.startswith(("http://", "https://")):
        return jsonify(error="http(s) URL required"), 400
    return jsonify(fetch_preview(url))
