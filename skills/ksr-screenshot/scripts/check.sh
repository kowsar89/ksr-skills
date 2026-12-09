#!/usr/bin/env bash
# Check what ksr-screenshot needs. Prints "ok", or each missing item with the command that installs it and exits 1.
set -uo pipefail

SCRIPTS=$(cd "$(dirname "$0")" && pwd)
DATA=${XDG_DATA_HOME:-$HOME/.local/share}/ksr-screenshot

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
python3 -c 'import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 9))' 2>/dev/null ||
  missing+=("Python 3.9+ with venv: $(pkg python 'python3 python3-venv' python3 python)")
"$DATA/venv/bin/python" -I -c '
from PIL import ImageFont, features
assert features.check("freetype2")
ImageFont.load_default(20)
' >/dev/null 2>&1 ||
  missing+=("Pillow, in $DATA (no sudo): bash $SCRIPTS/setup.sh")

if (( ${#missing[@]} )); then
  printf 'missing: %s\n' "${missing[@]}"
  exit 1
fi
echo ok
