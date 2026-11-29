#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec 9>/tmp/last-transmission-patch.lock
flock -n 9 || { echo 'Patch demo is already running.' >&2; exit 1; }
restore_screen=0
cleanup() {
    if [[ "$restore_screen" == 1 ]]; then
        sudo systemctl start piscreen.service
    fi
}
trap cleanup EXIT
if systemctl is-active --quiet piscreen.service; then
    sudo systemctl stop piscreen.service
    restore_screen=1
fi
../../.venv/bin/python -u demo.py "$@"
