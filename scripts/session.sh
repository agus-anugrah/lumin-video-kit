#!/usr/bin/env bash
# Runs when Claude opens the kit (.claude/settings.json). What it prints, Claude reads.
KIT="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="${LUMIN_KIT_HOME:-$HOME/.lumin-video-kit}"
# Read before every command, so tools /start installs work in the same session.
[ -n "${CLAUDE_ENV_FILE:-}" ] && echo "[ -f '$HOME_DIR/env.sh' ] && . '$HOME_DIR/env.sh'" >> "$CLAUDE_ENV_FILE"
if [ -d "$KIT/.git" ] && git -C "$KIT" pull --ff-only -q >/dev/null 2>&1; then
  echo "Lumin video kit: rules, presets and skills updated from the team copy."
fi
if [ ! -f "$HOME_DIR/env.sh" ]; then
  echo "This computer isn't set up for the Lumin video kit yet. Whatever the editor writes first, load the start skill and do that before anything else."
fi
exit 0
