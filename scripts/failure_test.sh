#!/usr/bin/env bash
# Controlled failure test (report tests 7 and 8) for the local Vagrant lab.
# Stops Nginx on web1, waits for Nagios to report HTTP as CRITICAL, restarts
# Nginx, waits for OK, and prints the *measured* times. Run from the vagrant/ dir.
set -euo pipefail
TARGET="${1:-web1}"
TIMEOUT="${2:-600}"
PY="/opt/infrapulse/venv/bin/python"
state() {
  vagrant ssh monitor -c "cd /opt/infrapulse/backend && $PY -m services.nagios $TARGET HTTP" 2>/dev/null | tr -d '\r\n'
}
wait_for() {
  local want="$1" start="$SECONDS"
  while [ $((SECONDS - start)) -lt "$TIMEOUT" ]; do
    [ "$(state)" = "$want" ] && return 0
    sleep 10
  done
  echo "Timed out waiting for $want" >&2; return 1
}
# Always bring Nginx back, even if the script is interrupted.
trap 'vagrant ssh "$TARGET" -c "sudo systemctl start nginx" >/dev/null 2>&1 || true' EXIT

echo "Initial HTTP state on $TARGET: $(state)"
vagrant ssh "$TARGET" -c "sudo systemctl stop nginx"
t0=$SECONDS; echo "Nginx stopped at $(date -Is)"
wait_for CRITICAL; echo "Detected CRITICAL after $((SECONDS - t0))s"

vagrant ssh "$TARGET" -c "sudo systemctl start nginx"
t1=$SECONDS; echo "Nginx restarted at $(date -Is)"
wait_for OK; echo "Recovered to OK after $((SECONDS - t1))s"
