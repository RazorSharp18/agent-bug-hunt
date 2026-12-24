"""File exports and note attachments."""
import os

from flask import Blueprint, abort, current_app, jsonify, request, send_file

from ..auth import login_required

bp = Blueprint("export", __name__)


@bp.get("/export")
@login_required
def export_file():
    name = request.args.get("file", "")
    if not name:
        return jsonify(error="file required"), 400
    path = os.path.join(current_app.config["EXPORT_DIR"], name)
    if not os.path.isfile(path):
        abort(404)
    return send_file(os.path.abspath(path))


@bp.get("/attachments/<path:name>")
@login_required
def attachment(name):
    base = os.path.realpath(current_app.config["ATTACHMENT_DIR"])
    path = os.path.realpath(os.path.join(base, name))
    if os.path.commonpath([base, path]) != base or not os.path.isfile(path):
        abort(404)
    return send_file(path)
