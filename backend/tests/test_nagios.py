import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services import nagios  # noqa: E402

# Test fixture only -- NOT real monitoring data.
FIXTURE = """
info {
    created=1700000000
}
hoststatus {
    host_name=web1
    current_state=0
    plugin_output=PING OK
    last_check=1700000100
    last_state_change=1700000000
}
servicestatus {
    host_name=web1
    service_description=HTTP
    current_state=2
    plugin_output=Connection refused
    last_check=1700000100
    last_state_change=1700000090
}
"""


def test_parse_status_blocks():
    kinds = [k for k, _ in nagios.parse_status(FIXTURE)]
    assert kinds == ["info", "hoststatus", "servicestatus"]


def test_read_status_and_alerts(tmp_path):
    f = tmp_path / "status.dat"
    f.write_text(FIXTURE)
    result = nagios.read_status(str(f))
    assert result["available"] is True
    assert result["services"][0]["state"] == "CRITICAL"
    assert len(nagios.alerts(result)) == 1


def test_missing_file_is_unavailable_not_healthy(tmp_path):
    result = nagios.read_status(str(tmp_path / "nope.dat"))
    assert result["available"] is False
    assert "hosts" not in result
