#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -x .venv/bin/python ]]; then
    echo 'Create .venv and install requirements-pi.txt first.' >&2
    exit 1
fi
exec 9>/tmp/last-transmission.lock
flock -n 9 || { echo 'Last Transmission is already running.' >&2; exit 1; }
restore_screen=0
cleanup() {
    if [[ "$restore_screen" == 1 ]]; then
        sudo systemctl start piscreen.service
    fi
}
trap cleanup EXIT
screen_state=$(systemctl is-active piscreen.service || true)
if [[ "$screen_state" == active || "$screen_state" == activating ]]; then
    sudo systemctl stop piscreen.service
    restore_screen=1
fi
.venv/bin/python run.py "$@"
