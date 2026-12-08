#!/usr/bin/env bash
# Install faster-whisper and its model in their own folder. Remove that folder to uninstall.
set -euo pipefail

DATA=${XDG_DATA_HOME:-$HOME/.local/share}/ksr-video-watch
MODEL=${KSR_VIDEO_WATCH_MODEL:-medium}

python3 -m venv "$DATA/venv"
"$DATA/venv/bin/pip" install -q faster-whisper
"$DATA/venv/bin/python" -I -c '
import sys
from faster_whisper import download_model
download_model(sys.argv[1], cache_dir=sys.argv[2])
' "$MODEL" "$DATA/models"
echo "installed in $DATA"
