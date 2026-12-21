---
name: my-batches
description: Start work on a Lumin batch. Lists the batches assigned to the editor in the Lumin app, lets them pick one, pulls its brief and script into a job folder, then goes straight on to research. Use for /my-batches, "my batches", "what do I have", "which batches are mine", "start a batch", "pull batch L4061…".
---

# My batches

The first step of every job. Everything comes from the **Lumin connector** (`lumin` in `.mcp.json`), signed in as
the editor, so they only ever see their own batches.

## Moving on by itself

Go on to the next step without asking, **unless** that step costs money (anything that generates on Sume) or its
result needs the editor's decision. So here: stop once, for the pick. After that, pull, research and draft the
plan without asking, and stop at the plan.

## 1. List

Call the connector's `my_batches` tool. If it isn't there, the editor isn't signed in: tell them to run `/mcp`,
pick **lumin**, sign in with their Lumin account and click Allow, then stop.

Show the list as it comes (numbered, code, name, format, stage, launch date, strategist), keep PRIORITY visible,
and ask: **"Which one are we working on?"** Stop here. A number, a code or part of the name all count as a pick.

If they have none: say so in one line and stop.

## 2. Pull the batch

1. Call `get_batch` with the picked code.
2. Write its answer, exactly as it came, to `jobs/.incoming/<code>.md`: every line, the brief, the notes and the
   whole script. Make the folder if it isn't there (`jobs/` stays out of git).
3. Run `python3 scripts/start_job.py jobs/.incoming/<code>.md`. The first line it prints is the job folder; it
   writes `brief.md`, `script.txt` and the format family into it.
4. Tell the editor in three or four lines: the job folder, the format family and beat map, how long the script is,
   and anything missing (no script link, a doc that isn't shared, no format). Also give the strategist's newest
   note if the batch is in feedback or revisions: that's what they're fixing.

A script that couldn't be read is not a reason to stop: say what get_batch said (usually the doc isn't shared by
link) and ask the editor to paste the script, or to ask the strategist to share it.

## 3. Go on

Without asking, carry on with the **research** skill for this batch (step 0 of `ai-ad`), then draft the plan. The
plan is the next stop: show it with what it will cost on Sume and wait for the editor's yes.

## Later in the day

`/my-batches` again shows the list; picking a batch that already has a job folder reuses that folder (start_job.py
finds it), so work in progress is never lost. `/resume` picks a job up where it stopped. `/submit` hands it in.
