#!/usr/bin/env bash
# Copies Vagrant's per-VM SSH keys to ~/.ssh/infrapulse with safe permissions
# so Ansible (e.g. running in WSL2) can use them.
# Usage: scripts/copy_vagrant_keys.sh [path-to-vagrant-dir]
set -euo pipefail
VAGRANT_DIR="${1:-$(dirname "$0")/../vagrant}"
DEST="$HOME/.ssh/infrapulse"
mkdir -p "$DEST" && chmod 700 "$DEST"
for key in "$VAGRANT_DIR"/.vagrant/machines/*/virtualbox/private_key; do
  name="$(basename "$(dirname "$(dirname "$key")")")"
  cp "$key" "$DEST/$name.key"
  chmod 600 "$DEST/$name.key"
  echo "copied key for $name"
done
