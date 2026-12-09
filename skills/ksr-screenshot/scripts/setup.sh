#!/usr/bin/env bash
# Install Pillow in its own folder. Remove that folder to uninstall.
set -euo pipefail

DATA=${XDG_DATA_HOME:-$HOME/.local/share}/ksr-screenshot

python3 -m venv "$DATA/venv"
"$DATA/venv/bin/python" -m pip install -q --upgrade "pillow>=10.1"
echo "installed in $DATA"
