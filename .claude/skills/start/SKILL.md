---
name: start
description: Set this computer up for the Lumin video kit, or repair it — installs what's missing, opens the Lumin and Sume sign-ins, checks everything, then shows the editor's batches. Use for /start, "set up", "get started", "is everything ready", "something is missing", "run the doctor", and in any session that opens with the note that this computer isn't set up yet.
---

# Start

The editor may never have used a terminal. You do the work; they click, sign in and pick a batch. One short line
before each step, no lists of tools, no log output.

## 1. Tools

Say: "I'll get this computer ready. It takes a few minutes; press Allow when I ask."

Run `bash scripts/start.sh` in the background (it downloads for a few minutes) and go on when it ends.
- Last line `READY` → next step.
- `FAILED` or `NOT READY` → read the line, fix what you can and run it again; it skips what's done. Still failing
  after two tries: tell the editor what to send Agus (that line, and Mac or Windows).
- Windows without `bash`: run `powershell -ExecutionPolicy Bypass -File scripts\start.ps1`. If it had to install Git,
  ask the editor to restart the Claude app, open this folder again and type `/start`.

Never use Homebrew, `sudo` or a system-wide install for this: everything belongs in `~/.lumin-video-kit`.

## 2. Sign-ins

Check whether you have the `lumin` tools (`my_batches`) and the `sume` tools (`balance`). For each one you don't:

1. Tell them what's coming: lumin is "your Lumin app login, then click Allow"; sume is "your Sume login: choose the
   **Lumin** workspace and leave 'Create and spend credits' on".
2. Run `bash scripts/signin.sh lumin` (then `sume`), in the background. It opens the browser and waits up to 5 minutes.
3. `SIGNED IN` → next. `MANUAL` or `NOT YET` → ask them to type `/mcp`, choose that name and sign in.

Never ask for a password or a code. No access in Lumin, or no Sume invitation: that's Agus's part, tell them to ask.

A sign-in only counts in a new session. If you had to do any, finish with: "All set. Open a new session in this folder
and type `/my-batches`." Stop there.

## 3. First batch

Everything was already connected → load the `my-batches` skill and show their list.

## Optional tools

Don't install or mention these during setup. When a job needs one, say what it is in one line and run it:

| Needed for | Run |
|---|---|
| Motion graphics (the `graphics` skill) | `bash scripts/start.sh graphics` |
| Claude working inside Premiere (the `premiere` skill) | `bash scripts/start.sh premiere`, then its NEXT line |
| Checking that music has no vocals | `bash scripts/start.sh vocals` (about 1 GB) |

`bash scripts/start.sh --check` shows what's there without installing.
