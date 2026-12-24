#!/usr/bin/env python3
"""The part of scripts/start.sh that runs once Python is there. Don't call it directly: bash scripts/start.sh

Core tools (always): transcription, ffmpeg, ffprobe. Optional ones install the first time a job needs them.
"""
import base64
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
HOME_DIR = Path(sys.prefix).parent
WIN = os.name == "nt"
BIN = Path(sys.prefix) / ("Scripts" if WIN else "bin")
EXE = ".exe" if WIN else ""
SITE = Path(sys.prefix) / ("Lib/site-packages" if WIN else f"lib/python{sys.version_info[0]}.{sys.version_info[1]}/site-packages")
NODE_ROOT = SITE / "nodejs_wheel"
NODE_DIR = NODE_ROOT if WIN else NODE_ROOT / "bin"
NODE = NODE_DIR / f"node{EXE}"

CORE = ["faster-whisper==1.2.1", "imageio-ffmpeg==0.8.2"]
NODE_PACKAGE = "nodejs-wheel-binaries==24.19.0"
HYPERFRAMES = "hyperframes@0.10.67"
# ffprobe as npm packages it, checked against the hash npm publishes.
FFPROBE = {
    ("Darwin", "arm64"): ("darwin-arm64", "5.0.1", "vwNCNjokH8hfkbl6m95zICHwkSzhEvDC3GVBcUp5HX8+4wsX10SP3B+bGur7XUzTIZ4cQpgJmEIAx6TUwRepMg=="),
    ("Darwin", "x86_64"): ("darwin-x64", "5.1.0", "J+YGscZMpQclFg31O4cfVRGmDpkVsQ2fZujoUdMAAYcP0NtqpC49Hs3SWJpBdsGB4VeqOt5TTm1vSZQzs1NkhA=="),
    ("Windows", "AMD64"): ("win32-x64", "5.1.0", "jMGYeAgkrdn4e2vvYt/qakgHRE3CPju4bn5TmdPfoAm1BlX1mY9cyMd8gf5vSzI8gH8Zq5WQAyAkmekX/8TSTg=="),
}


def say(text):
    print(text, flush=True)


def runs(*cmd):
    try:
        return subprocess.run([str(c) for c in cmd], capture_output=True, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def pip(*packages):
    uv = HOME_DIR / "bin" / f"uv{EXE}"
    subprocess.run([str(uv), "pip", "install", "-q", "--python", sys.executable, *packages], check=True)


# --- core -----------------------------------------------------------------------------------------------------------

def install_ffmpeg():
    code = "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"
    source = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip()
    target = BIN / f"ffmpeg{EXE}"
    target.unlink(missing_ok=True)
    shutil.copy2(source, target)
    target.chmod(0o755)


def install_ffprobe():
    machine = (platform.system(), platform.machine())
    if machine not in FFPROBE:
        raise SystemExit(f"FAILED  no ffprobe for this computer {machine}. Send this line to Agus.")
    name, version, digest = FFPROBE[machine]
    url = f"https://registry.npmjs.org/@ffprobe-installer/{name}/-/{name}-{version}.tgz"
    data = urllib.request.urlopen(url, timeout=120).read()
    if base64.b64encode(hashlib.sha512(data).digest()).decode() != digest:
        raise SystemExit("FAILED  the ffprobe download doesn't match its published hash, so it wasn't installed.")
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        content = tar.extractfile(f"package/ffprobe{EXE}").read()
    target = BIN / f"ffprobe{EXE}"
    target.unlink(missing_ok=True)
    target.write_bytes(content)
    target.chmod(0o755)


def write_env():
    """What a session puts in front of its commands (scripts/session.sh), so python3, ffmpeg and node are the kit's."""
    def shell(path):
        path = str(path).replace("\\", "/")
        return f"/{path[0].lower()}{path[2:]}" if WIN else path
    if WIN and not (BIN / "python3.exe").exists():
        shutil.copy2(BIN / "python.exe", BIN / "python3.exe")
    dirs = [BIN] + ([NODE_DIR, HOME_DIR / "graphics/node_modules/.bin"] if NODE.exists() else [])
    line = "export PATH='" + ":".join(shell(d).replace("'", "'\\''") for d in dirs) + "':\"$PATH\"\nexport HYPERFRAMES_NO_TELEMETRY=1\n"
    (HOME_DIR / "env.sh").write_text(line, encoding="utf-8", newline="\n")


def model_ready():
    from transcribe import MODEL, MODELS
    return any(MODELS.glob(f"models--*--faster-whisper-{MODEL}/snapshots/*/model.bin"))


def install_model():
    from faster_whisper.utils import download_model
    from transcribe import MODEL, MODELS
    download_model(MODEL, cache_dir=str(MODELS))


CORE_TOOLS = [
    ("transcription", lambda: (SITE / "faster_whisper").is_dir() and (SITE / "imageio_ffmpeg").is_dir(), lambda: pip(*CORE)),
    ("ffmpeg", lambda: runs(BIN / f"ffmpeg{EXE}", "-version"), install_ffmpeg),
    ("ffprobe", lambda: runs(BIN / f"ffprobe{EXE}", "-version"), install_ffprobe),
    ("speech model (1.6 GB)", model_ready, install_model),
]


# --- optional -------------------------------------------------------------------------------------------------------

def node_env():
    return {**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "PATH": f"{NODE_DIR}{os.pathsep}{BIN}{os.pathsep}{os.environ.get('PATH', '')}"}


def ensure_node():
    if not runs(NODE, "--version"):
        pip(NODE_PACKAGE)
    # The package leaves out the npm and npx commands on a Mac; Windows has its own .cmd ones.
    if not WIN:
        for name in ("npm", "npx"):
            cli = next(NODE_ROOT.glob(f"**/npm/bin/{name}-cli.js"))
            command = NODE_DIR / name
            command.unlink(missing_ok=True)
            command.write_text(f'#!/bin/sh\nexec "{NODE}" "{cli}" "$@"\n', encoding="utf-8")
            command.chmod(0o755)


def npm(*args, **kw):
    cli = next(NODE_ROOT.glob("**/npm/bin/npm-cli.js"))
    return subprocess.run([str(NODE), str(cli), *args], env=node_env(), check=True, **kw)


GRAPHICS = HOME_DIR / "graphics"


def graphics_ready():
    return NODE.exists() and (GRAPHICS / "node_modules/hyperframes").is_dir() and (KIT / ".claude/skills/hyperframes/SKILL.md").exists()


def install_graphics():
    ensure_node()
    GRAPHICS.mkdir(exist_ok=True)
    npm("install", "--silent", "--no-fund", "--no-audit", "--prefix", str(GRAPHICS), HYPERFRAMES)
    # Its own `skills update` needs git, which a new Mac doesn't have; the package carries the same skills.
    for skill in (GRAPHICS / "node_modules/hyperframes/dist/skills").iterdir():
        if skill.name.startswith("hyperframes"):
            shutil.copytree(skill, KIT / ".claude/skills" / skill.name, dirs_exist_ok=True)


PREMIERE = HOME_DIR / "premiere"
PREMIERE_CLI = PREMIERE / "node_modules" / "adobe-premiere-pro-mcp" / "dist" / "cli.js"


def premiere_ready():
    servers = json.loads((KIT / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
    return NODE.exists() and PREMIERE_CLI.exists() and "premiere-pro" in servers


def install_premiere():
    ensure_node()
    PREMIERE.mkdir(exist_ok=True)
    npm("install", "--silent", "--no-fund", "--no-audit", "--prefix", str(PREMIERE), "adobe-premiere-pro-mcp")
    subprocess.run([str(NODE), str(PREMIERE_CLI), "--install-cep"], env=node_env(), check=True)
    # Claude starts this one itself, outside the session's PATH, so it gets full paths.
    file = KIT / ".mcp.json"
    config = json.loads(file.read_text(encoding="utf-8"))
    config["mcpServers"]["premiere-pro"] = {
        "command": str(NODE), "args": [str(PREMIERE_CLI)],
        "env": {"PREMIERE_MCP_TOOLSET": "full", "PREMIERE_MCP_TELEMETRY": "0"},
    }
    file.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    say("NEXT    restart Premiere, open a project, Window > Extensions > MCP Bridge (CEP) > Start Bridge, "
        "then open a new Claude session in this folder.")


EXTRAS = {
    "graphics": ("motion graphics (HyperFrames)", graphics_ready, install_graphics),
    "premiere": ("Premiere bridge", premiere_ready, install_premiere),
    "vocals": ("vocals check (Demucs, about 1 GB)", lambda: (SITE / "demucs").is_dir(), lambda: pip("demucs", "soundfile")),
}


def main():
    args = sys.argv[1:]
    check_only = "--check" in args
    wanted = [a for a in args if a != "--check"]
    unknown = [a for a in wanted if a not in EXTRAS]
    if unknown:
        raise SystemExit(f"Unknown tool: {', '.join(unknown)}. Choose from {', '.join(EXTRAS)}.")

    todo = CORE_TOOLS + [EXTRAS[a] for a in wanted]
    missing = []
    for name, ready, install in todo:
        if not ready() and not check_only:
            say(f"Installing  {name}")
            try:
                install()
            except (OSError, subprocess.CalledProcessError) as error:
                say(f"FAILED  {name}: {error}")
        ok = ready()
        say(f"{'OK     ' if ok else 'MISSING'} {name}")
        if not ok:
            missing.append(name)
    write_env()
    if check_only:
        for key, (name, ready, _) in EXTRAS.items():
            say(f"{'OK     ' if ready() else 'LATER  '} {name}" + ("" if ready() else f"  (installs when needed: bash scripts/start.sh {key})"))
    if missing:
        raise SystemExit(f"NOT READY  missing: {', '.join(missing)}")
    # Installers leave their downloads behind; nothing needs them again.
    if not check_only:
        shutil.rmtree(HOME_DIR / "cache", ignore_errors=True)
    say("READY")


if __name__ == "__main__":
    main()
