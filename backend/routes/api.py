import hmac
import os

from flask import Blueprint, current_app, jsonify, request

from services import ansible_state, db, infra, nagios

api = Blueprint("api", __name__)
MAX_LEN = {"version": 64, "target": 128, "note": 256}


@api.get("/health")
def health():
    return jsonify(status="ok")


@api.get("/status")
def status():
    return jsonify(nagios.read_status())


@api.get("/alerts")
def alerts():
    st = nagios.read_status()
    return jsonify(available=st["available"], source=st["source"],
                   reason=st.get("reason"), alerts=nagios.alerts(st))


@api.get("/logs")
def logs():
    return jsonify(nagios.tail_log())


@api.get("/infrastructure")
def infrastructure():
    return jsonify(infra.read_infra())


@api.get("/configuration")
def configuration():
    return jsonify(ansible_state.read_run())


@api.get("/deployments")
def deployments():
    return jsonify(source="InfraPulse SQLite",
                   deployments=db.list_deployments(current_app.config["DB_PATH"]))


@api.post("/deployments")
def record_deployment():
    """Called by the Ansible deploy playbook. Requires X-API-Token."""
    expected = os.environ.get("INFRAPULSE_API_TOKEN", "")
    supplied = request.headers.get("X-API-Token", "")
    if not expected:
        return jsonify(error="Recording is disabled: no API token configured"), 403
    if not hmac.compare_digest(expected, supplied):
        return jsonify(error="Invalid token"), 401

    body = request.get_json(silent=True) or {}
    clean = {}
    for field in ("version", "target"):
        value = str(body.get(field, "")).strip()
        if not value or len(value) > MAX_LEN[field]:
            return jsonify(error=f"'{field}' is required (max {MAX_LEN[field]} chars)"), 400
        clean[field] = value
    note = str(body.get("note", "")).strip()
    if len(note) > MAX_LEN["note"]:
        return jsonify(error="'note' is too long"), 400
    if body.get("status") not in ("success", "failed"):
        return jsonify(error="'status' must be 'success' or 'failed'"), 400

    db.add_deployment(current_app.config["DB_PATH"], clean["version"],
                      clean["target"], body["status"], note)
    return jsonify(recorded=True), 201
