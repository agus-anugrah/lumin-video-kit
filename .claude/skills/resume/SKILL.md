---
name: resume
description: Pick a job back up where it stopped — lists the job folders, reads the chosen one's job.md, checks the batch for new strategist notes, says where it stands and carries on to the next step. Use for /resume, "continue", "lanjut", "where was I", "pick up batch L…", or at the start of a session about work already begun.
---

# Resume

## 1. Which job

The editor named one (a code, part of the name, or "the last one") → use it. Otherwise list the folders in `jobs/`
(skip `.incoming` and folders starting with `_`), newest first, at most 10: folder, batch code, and the last done
step from each `job.md`. Ask which one. **Stop** for the pick.

## 2. Where it stands

Read the job's `job.md` (Steps, Shots, spend, decisions), `brief.md`, and what's in `stills/`, `clips/`, `vo/`,
`audio/`, `timeline/`, `renders/`. A step counts as done only if `job.md` says so **and** its files are there.

If it's a batch job, call `get_batch` with its code and compare: a new strategist note or a stage change since the
job started (Feedback given, Working on revisions) comes first. Save the fresh answer over
`jobs/.incoming/<code>.md`; don't overwrite the job's `brief.md` or `script.txt` unless the script changed, and
then say so.

Tell the editor in three or four lines: the batch, the last done step, what's waiting (and any new note), the Sume
spend so far.

## 3. Carry on

Load the skill for the next step (`ai-ad`, `broll`, `voice-music`, `submit` …) and go on by the usual rule: move on
by yourself unless the step costs money on Sume or needs the editor's decision. A stop that was open when the job
paused (a plan, a voice, a storyboard waiting for "go") is asked again; an old "go" in `job.md` doesn't cover new
spending.
