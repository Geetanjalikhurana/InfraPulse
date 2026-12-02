import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services import ansible_state  # noqa: E402


def test_reads_run_record(tmp_path):
    f = tmp_path / "run.json"
    f.write_text(json.dumps({"playbook": "site.yml", "finished_at": 1, "managed_nodes": 3}))
    result = ansible_state.read_run(str(f))
    assert result["available"] is True and result["managed_nodes"] == 3


def test_missing_record_is_unavailable(tmp_path):
    assert ansible_state.read_run(str(tmp_path / "none.json"))["available"] is False
