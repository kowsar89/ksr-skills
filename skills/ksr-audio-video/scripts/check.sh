#!/usr/bin/env bash
# Check what ksr-audio-video needs for an engine (soniox, the default, or whisper).
# Prints "ok", or each missing item with the command that installs it and exits 1.
set -uo pipefail

ENGINE=${1:-soniox}

SCRIPTS=$(cd "$(dirname "$0")" && pwd)
DATA=${XDG_DATA_HOME:-$HOME/.local/share}/ksr-audio-video
MODEL=${KSR_AUDIO_VIDEO_MODEL:-medium}

# Install command for a system package: pkg <brew> <apt> <dnf> <pacman>
pkg() {
  if [[ $(uname -s) == Darwin ]]; then echo "brew install $1"
  elif command -v apt-get >/dev/null; then echo "sudo apt install $2"
  elif command -v dnf >/dev/null; then echo "sudo dnf install $3"
  elif command -v pacman >/dev/null; then echo "sudo pacman -S $4"
  else echo "install $2 with your package manager"
  fi
}

missing=()
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null ||
  missing+=("ffmpeg: $(pkg ffmpeg ffmpeg ffmpeg ffmpeg)")
python3 -c 'import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 9))' 2>/dev/null ||
  missing+=("Python 3.9+ with venv: $(pkg python 'python3 python3-venv' python3 python)")
if [[ $ENGINE == whisper ]]; then
  "$DATA/venv/bin/python" -I -c '
import sys
from faster_whisper import download_model
download_model(sys.argv[1], cache_dir=sys.argv[2], local_files_only=True)
' "$MODEL" "$DATA/models" >/dev/null 2>&1 ||
    missing+=("faster-whisper and its $MODEL model, in $DATA (no sudo): KSR_AUDIO_VIDEO_MODEL=$MODEL bash $SCRIPTS/setup.sh")
else
  [[ -n ${SONIOX_API_KEY:-} ]] ||
    missing+=("SONIOX_API_KEY: create a key at https://console.soniox.com and export it in your shell profile, or use --engine whisper")
fi

if (( ${#missing[@]} )); then
  printf 'missing: %s\n' "${missing[@]}"
  exit 1
fi
echo ok
