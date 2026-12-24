#!/usr/bin/env bash
# Gets this computer ready for the Lumin video kit. Claude runs it for /start; it's safe to run again.
#   bash scripts/start.sh             install what's missing, then check
#   bash scripts/start.sh --check     only check
#   bash scripts/start.sh graphics    add an optional tool: graphics | premiere | vocals
# Everything goes into ~/.lumin-video-kit, so there's no Homebrew, no administrator password, and a newer kit folder
# doesn't have to install it again. Delete that folder to undo it all.
set -uo pipefail
cd "$(dirname "$0")/.."
HOME_DIR="${LUMIN_KIT_HOME:-$HOME/.lumin-video-kit}"
export UV_PYTHON_INSTALL_DIR="$HOME_DIR/python" UV_CACHE_DIR="$HOME_DIR/cache"
PY="$HOME_DIR/venv/bin/python"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) PY="$HOME_DIR/venv/Scripts/python.exe";; esac

if ! "$PY" -c "" 2>/dev/null; then
  if [ "${1:-}" = "--check" ]; then echo "NOT SET UP  run: bash scripts/start.sh"; exit 1; fi
  mkdir -p "$HOME_DIR/bin"
  UV="$HOME_DIR/bin/uv"
  if ! "$UV" --version >/dev/null 2>&1; then
    echo "Getting the installer (uv)"
    curl -LsSf https://astral.sh/uv/install.sh -o "$HOME_DIR/uv-install.sh" \
      && UV_UNMANAGED_INSTALL="$HOME_DIR/bin" sh "$HOME_DIR/uv-install.sh" >/dev/null 2>&1
    rm -f "$HOME_DIR/uv-install.sh"
    "$UV" --version >/dev/null 2>&1 || { echo "FAILED  couldn't download the installer from astral.sh. Check the internet connection, then run this again."; exit 1; }
  fi
  echo "Getting Python"
  "$UV" venv -q --clear --managed-python --python 3.11 "$HOME_DIR/venv" || { echo "FAILED  couldn't install Python (see above)."; exit 1; }
fi
exec "$PY" scripts/setup.py "$@"
