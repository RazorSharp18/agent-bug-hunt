"""Local hot-reload server for UI work. Refuses to start outside development."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from teamnotes import create_app  # noqa: E402

if __name__ == "__main__":
    if os.environ.get("TEAMNOTES_ENV") != "development":
        sys.exit("devserver.py is for local development only")
    create_app().run(host="127.0.0.1", port=5001, debug=True)
