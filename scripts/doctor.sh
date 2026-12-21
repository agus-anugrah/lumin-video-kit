#!/usr/bin/env bash
# Checks that this computer is ready for the Lumin video kit.  bash scripts/doctor.sh
cd "$(dirname "$0")/.."
ok=1
good() { echo "OK      $1"; }
bad()  { echo "MISSING $1  -> $2"; ok=0; }
info() { echo "INFO    $1"; }
check() { if command -v "$1" >/dev/null 2>&1; then good "$1"; else bad "$1" "$2"; fi; }

check claude     "install Claude Code (or use the Claude desktop app, Code tab)"
check node       "run the setup script"
check ffmpeg     "run the setup script"

PY=.venv/bin/python; [ -x "$PY" ] || PY=.venv/Scripts/python.exe
if [ -x "$PY" ]; then
  "$PY" -c "import whisperx" 2>/dev/null && good "whisperx" || \
    { "$PY" -c "import faster_whisper" 2>/dev/null && info "faster-whisper only (whisperx missing, transcripts still work)" || bad "transcription" "run the setup script"; }
  "$PY" -c "import demucs" 2>/dev/null && good "demucs (vocals check)" || bad "demucs" "run the setup script"
else
  bad "Python tools (.venv)" "run the setup script"
fi

if command -v premiere-pro-mcp >/dev/null 2>&1; then good "premiere-pro-mcp (start the bridge in Premiere: Window > Extensions > MCP Bridge (CEP))"
else info "no Premiere bridge (fine for CapCut editors)"; fi

found() { ls -d "$HOME/.claude/skills/$1" ".claude/skills/$1" "$HOME/.agents/skills/$1" ".agents/skills/$1" >/dev/null 2>&1; }
found hyperframes         && good "HyperFrames skills" || info "HyperFrames skills not found (npx hyperframes skills update)"
info "connectors: in Claude Code type /mcp; lumin and sume must show connected (sign in to each once)"

n=$(find references/product -type f ! -name '.*' 2>/dev/null | wc -l | tr -d ' ')
info "$n product photo(s) in references/product (product shots need them)"
n=$(find references/style/loved -type f ! -name '.*' 2>/dev/null | wc -l | tr -d ' ')
info "$n loved style example(s) in references/style/loved"

[ $ok = 1 ] && echo "Ready." || echo "Fix the MISSING lines above, then run this again."
