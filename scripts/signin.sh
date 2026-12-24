#!/usr/bin/env bash
# Opens the browser so the editor can sign in to a connector:  bash scripts/signin.sh lumin | sume
# Waits until they've finished (up to 5 minutes). Never asks for or sees a password.
cd "$(dirname "$0")/.."
case "${1:-}" in lumin|sume) ;; *) echo "Say which one: lumin or sume"; exit 2;; esac
URL="$(grep -A3 "\"$1\"" .mcp.json | sed -n 's/.*"url": "\(.*\)".*/\1/p')"
CLAUDE="${CLAUDE_CODE_EXECPATH:-$(command -v claude)}"
if [ -z "$CLAUDE" ] || ! command -v script >/dev/null || [ "$(uname -s)" != Darwin ]; then
  echo "MANUAL  type /mcp in Claude Code, choose $1 and sign in"; exit 3
fi
"$CLAUDE" mcp add --scope local --transport http "$1" "$URL" >/dev/null 2>&1   # fails harmlessly when it's already there
# The sign-in only starts in a terminal, so it gets one.
LOG="$(mktemp)"
script -q "$LOG" "$CLAUDE" mcp login "$1" </dev/null >/dev/null 2>&1 &
PID=$!
for _ in $(seq 1 100); do kill -0 $PID 2>/dev/null || break; sleep 3; done
kill $PID 2>/dev/null
STATE="$("$CLAUDE" mcp list 2>/dev/null | grep "^$1:")"
rm -f "$LOG"
case "$STATE" in
  *Connected*) echo "SIGNED IN  $1";;
  *) echo "NOT YET  $1. Try again, or type /mcp, choose $1 and sign in"; exit 1;;
esac
