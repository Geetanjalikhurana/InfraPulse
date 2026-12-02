"""Read-only adapter for the Nagios status.dat file."""
import os
import sys
import time

HOST_STATES = {0: "UP", 1: "DOWN", 2: "UNREACHABLE"}
SERVICE_STATES = {0: "OK", 1: "WARNING", 2: "CRITICAL", 3: "UNKNOWN"}
STALE_AFTER_SECONDS = 300

STATUS_FILE = os.environ.get("NAGIOS_STATUS_FILE", "/var/lib/nagios4/status.dat")
LOG_FILE = os.environ.get("NAGIOS_LOG_FILE", "/var/log/nagios4/nagios.log")


def parse_status(text):
    """Parse status.dat text into a list of (block_type, dict) tuples."""
    blocks, current_type, current = [], None, None
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.endswith("{"):
            current_type, current = line[:-1].strip(), {}
        elif line == "}":
            if current_type is not None:
                blocks.append((current_type, current))
            current_type, current = None, None
        elif current is not None and "=" in line:
            key, value = line.split("=", 1)
            current[key.strip()] = value.strip()
    return blocks


def _int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def read_status(path=None, now=None):
    path = path or STATUS_FILE
    now = now or time.time()
    try:
        mtime = os.stat(path).st_mtime
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            blocks = parse_status(fh.read())
    except OSError as exc:
        return {
            "available": False,
            "source": "Nagios status.dat",
            "reason": f"Cannot read status file: {exc.strerror}",
        }

    hosts, services = [], []
    for kind, data in blocks:
        if kind == "hoststatus":
            hosts.append({
                "host": data.get("host_name"),
                "state": HOST_STATES.get(_int(data.get("current_state")), "UNKNOWN"),
                "output": data.get("plugin_output", ""),
                "last_check": _int(data.get("last_check")),
                "last_state_change": _int(data.get("last_state_change")),
            })
        elif kind == "servicestatus":
            services.append({
                "host": data.get("host_name"),
                "service": data.get("service_description"),
                "state": SERVICE_STATES.get(_int(data.get("current_state")), "UNKNOWN"),
                "output": data.get("plugin_output", ""),
                "last_check": _int(data.get("last_check")),
                "last_state_change": _int(data.get("last_state_change")),
            })

    return {
        "available": True,
        "source": "Nagios status.dat",
        "file_updated": int(mtime),
        "stale": (now - mtime) > STALE_AFTER_SECONDS,
        "hosts": hosts,
        "services": services,
    }


def alerts(status):
    if not status.get("available"):
        return []
    items = [dict(s, kind="service") for s in status["services"] if s["state"] != "OK"]
    items += [dict(h, kind="host", service=None) for h in status["hosts"] if h["state"] != "UP"]
    return items


def tail_log(path=None, lines=100):
    path = path or LOG_FILE
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return {"available": True, "source": "nagios.log",
                    "lines": fh.read().splitlines()[-lines:]}
    except OSError as exc:
        return {"available": False, "source": "nagios.log",
                "reason": f"Cannot read log file: {exc.strerror}"}


if __name__ == "__main__":
    # Usage: python -m services.nagios <host> <service>   (used by scripts/failure_test.sh)
    if len(sys.argv) != 3:
        sys.exit("usage: python -m services.nagios <host> <service>")
    result = read_status()
    state = next(
        (s["state"] for s in result.get("services", [])
         if s["host"] == sys.argv[1] and s["service"] == sys.argv[2]),
        "NOT_FOUND",
    )
    print(state)
