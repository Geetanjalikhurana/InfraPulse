"""Reads the run summary that the Ansible site playbook writes on the monitor node."""
import json
import os

RUN_FILE = os.environ.get("ANSIBLE_RUN_FILE", "/opt/infrapulse/data/ansible_run.json")


def read_run(path=None):
    path = path or RUN_FILE
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return {
            "available": True,
            "source": "Ansible run record (site.yml)",
            "file_updated": int(os.stat(path).st_mtime),
            "playbook": data.get("playbook"),
            "finished_at": data.get("finished_at"),
            "ansible_version": data.get("ansible_version"),
            "managed_nodes": data.get("managed_nodes"),
            "app_version": data.get("app_version"),
        }
    except (OSError, ValueError) as exc:
        return {"available": False, "source": "Ansible run record (site.yml)",
                "reason": f"No Ansible run recorded yet: {exc}"}
