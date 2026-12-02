"""InfraPulse backend: a small, read-mostly API for the dashboard.

Nagios stays the source of truth for host/service state. This API never
executes commands supplied by browser users.
"""
import os

from flask import Flask, send_from_directory

from routes.api import api
from services.db import init_db

FRONTEND_DIR = os.path.abspath(
    os.environ.get(
        "FRONTEND_DIR",
        os.path.join(os.path.dirname(__file__), "..", "frontend"),
    )
)


def create_app() -> Flask:
    app = Flask(__name__, static_folder=None)
    app.config["DB_PATH"] = os.environ.get("INFRAPULSE_DB", "infrapulse.db")
    init_db(app.config["DB_PATH"])
    app.register_blueprint(api, url_prefix="/api")

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.get("/<path:name>")
    def assets(name):
        return send_from_directory(FRONTEND_DIR, name)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=5000)
