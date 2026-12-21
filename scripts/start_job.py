#!/usr/bin/env python3
"""Start a job from a batch the Lumin connector's get_batch returned.

Usage: python3 scripts/start_job.py <file with get_batch's answer>

Makes (or finds) the job folder, writes brief.md (the whole answer) and script.txt (the script's text),
notes the format family and its beat map, and prints the job folder on the first line.
"""
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / "scripts"))
from lumin_batch import format_family  # noqa: E402  (the same family map `lumin_batch.py get` used)


def field(text, label):
    m = re.search(rf"^- {re.escape(label)}: (.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    answer = Path(sys.argv[1]).read_text(encoding="utf-8")
    title = re.search(r"^# (L\d+) · (.+)$", answer, re.M)
    if not title:
        raise SystemExit("That isn't get_batch's answer: it has no '# L… · name' line.")
    code, name = title.group(1), title.group(2).strip()

    out = subprocess.run([sys.executable, str(KIT / "scripts" / "new_job.py"), f"{code} {name}",
                          "--editor", field(answer, "Editor"), "--batch", f"{code} {name}"],
                         capture_output=True, text=True, check=True).stdout.strip()
    job = Path(out.splitlines()[-1])

    script = re.search(r"^## Script\n```text\n(.*?)\n```", answer, re.M | re.S)
    script_text = script.group(1) if script else ""
    if script_text:
        (job / "script.txt").write_text(script_text, encoding="utf-8")

    family = format_family(field(answer, "Format"), script_text)
    if family:
        family_note = f"**{family[1]}** (from {family[3]}). Beat map: `{family[2]}`. Plan the ad on these beats."
    else:
        family_note = "Unknown: no format in the app or the script header. Ask the strategist (see `playbook/formats/README.md`)."
    (job / "brief.md").write_text(f"{answer.rstrip()}\n\n## Format family\n\n{family_note}\n", encoding="utf-8")

    jm = job / "job.md"
    s = jm.read_text(encoding="utf-8")
    placeholder = "## Brief\n\n(what the ad is, angle, who's on screen, length, never-show list)"
    if placeholder in s:
        jm.write_text(s.replace(placeholder, f"## Brief\n\nSee brief.md and script.txt (batch {code} in the Lumin app)."),
                      encoding="utf-8")

    print(job)
    print(f"{code} {name} · {field(answer, 'Format') or 'no format'} · {field(answer, 'Stage') or '?'}")
    print(f"brief.md written · " + (f"script.txt ({len(script_text):,} characters)" if script_text else "no script text"))
    print(f"format family: {family[1]} -> {family[2]}" if family else "format family: unknown, ask the strategist")


if __name__ == "__main__":
    main()
