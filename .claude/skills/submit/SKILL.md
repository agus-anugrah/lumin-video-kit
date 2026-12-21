---
name: submit
description: Hand a finished Lumin batch in to the app — final cut links on its hooks, a note for the strategist with what was made, flags and the Sume spend, then on to review (the strategist gets a Slack DM). Use for /submit, "submit", "send it for review", "hand it in", "kirim ke strategist", or after the editor says the Premiere edit is exported and uploaded.
---

# Submit

The last step of a batch job. It writes to the Lumin app as the editor, through the `lumin` connector's
`submit_result` tool: the same as pressing **Submit for review** on the batch page, plus the links and a note.
A first cut goes to **Needs review**; a revision (batch in Feedback given or Working on revisions) goes to
**Done with revisions**. The strategist gets a Slack DM.

## 1. Which job

The job in this conversation, or the one the editor names. Read its `job.md` and `brief.md` for the batch code
(L…). No batch code (not a batch job) = nothing to submit to: say so and stop.

## 2. Checks first (free, no stop)

If `review/REVIEW.md` is missing or older than the last render, run the `finish` skill on the final export first.
Anything it flags goes into the note below; a failed check is the editor's call, not a reason to stop by itself.

## 3. The links (stop)

The strategist reviews the **final cut from Premiere**, uploaded to Frame.io as usual (Google Drive is fine for
CapCut editors). Ask for one share link per hook, numbered as the batch's hooks (`get_batch` lists them). The kit's
own review render is not the final unless the editor says so. **Stop** until they paste the links.

## 4. The note

Draft it from `job.md` in plain lines, at most ~12:
- what was made: format, length, how many hooks and what differs between them
- what to look at: the choices the strategist should check (voice, the protagonist, anything off-brief)
- flags: claims, REAL NEEDED shots, rules from `finish` that couldn't be met and why
- for a revision: each strategist note and what changed for it
- **Sume spend**: the total in dollars from `job.md`, split roughly (stills, clips, voice/music)

End with: `Made with the lumin-video-kit (Claude Code + Sume).`

## 5. Confirm, then send (stop)

Show the links per hook and the note, and ask: **"Kirim ke strategist?"** Only on a clear yes call
`submit_result` with `batch`, `videos` ([{hook, link}]), `note`. If the editor wants to save links without moving
the batch, pass `send_for_review: false`.

Tell the editor what the tool answered (links saved, note posted, new stage, the batch link). Write
`Submitted <date> → <stage>` under Steps in `job.md`. If it refused something, say what and why; nothing is
retried without the editor.
