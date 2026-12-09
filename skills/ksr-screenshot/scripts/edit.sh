#!/usr/bin/env bash
# Run edit.py with the Pillow that setup.sh installed.
# Usage: edit.sh <in> <out> '<json list of edits>' | edit.sh <in> <out> --grid [STEP]
set -euo pipefail

SCRIPTS=$(cd "$(dirname "$0")" && pwd)
DATA=${XDG_DATA_HOME:-$HOME/.local/share}/ksr-screenshot

bash "$SCRIPTS/check.sh" >/dev/null || { bash "$SCRIPTS/check.sh"; exit 1; }
exec "$DATA/venv/bin/python" -I "$SCRIPTS/edit.py" "$@"
