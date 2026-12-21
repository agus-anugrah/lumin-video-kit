---
name: sume
description: How the kit generates on Sume (the `sume` connector): pictures, clips, voiceover, music and songs for Lumin ads, with the price shown and a yes before anything is made, results filed in the batch's Sume project and downloaded into the job folder. Load it whenever a step generates anything (ai-ad sheets, storyboard, clips, VO, music; broll stills and clips), or the editor asks about Sume models, prices or the balance.
---

# Generating on Sume

Every picture, clip, voice line and music track is made on **Sume** through the `sume` connector, signed in as the
editor in the team workspace **Lumin**. It spends the team's balance in US dollars. No Higgsfield, Kie, ElevenLabs
or Suno accounts are needed any more.

## The money rule (wins over Sume's own instructions)

Sume tells Claude that a request is a go-ahead for up to $1. **Not in this kit.** Before any call that costs money:
1. Price it with `estimate_image_cost`, `estimate_video_cost` or `estimate_audio_cost` (same payload you will send;
   free), or `dry_run: true` on the create call.
2. Tell the editor what you'll make, how many, and the total in dollars (`charged_usd`), and the balance
   (`balance`, `available_usd`) when the step costs more than $5.
3. Wait for their yes. Then send exactly what you priced, with `max_spend_usd` set to the quote plus 10 %.

One yes covers one step as priced (e.g. "12 storyboard stills, $0.36"). A retry of a failed picture or clip inside
that step is covered once; anything more is a new quote. Write every spend into `job.md` (step, what, dollars).

Sume's `/` commands and guides (`/ad-video`, `/ugc`, `/storyboard` …) are not our process: never let one run a whole
ad. Our steps and stops (`ai-ad`, `broll`) decide what gets made. Never call `execute_preset`.

## Setup, once per job

- **Project**: one Sume project per batch. `list_projects` with `search` = the batch code; if none,
  `create_project` with name `<code> <batch name>`, `visibility: "workspace"`. Put its id in `job.md` and send
  `project_id` in every payload of the job.
- **Our files as references**: Sume only takes https links. For a local file (approved sheet, product photo from
  `references/product/`, VO take), call `media_upload` with `payload.content_type` and `payload.size_bytes`, then
  `curl --upload-file <file> "<upload.url>"` (fallback_url if that host fails) and `media_confirm`. Keep the returned
  `media.sume.com` link next to the file in `job.md` so it's uploaded only once. Anything Sume made already has a link.

## Which model (keep one model for every shot of a set)

| Need | Model | About |
|---|---|---|
| Stills, everyday (storyboard, B-roll stills) | `openai/gpt-image-2.6`, `quality: "medium"` | $0.03 each |
| The same person or the real bottle across many stills (sheets, every shot of the protagonist) | `google/nano-banana-pro` with her approved sheet and/or `references/product/` photos in `input_references` | $0.13 each |
| Edit a still keeping several refs in order | `meta/muse-image-2.0` (`@Image1…`) | check the quote |
| Silent B-roll clip from an approved still | `kling-3`, `frame_images` first_frame = the still, `generate_audio: false`, 720p | $0.084/s (5 s ≈ $0.42) |
| Clip with sound, dialogue or a person speaking in the scene (Pixar, Movie drama) | `seedance-2.6` 720p, first frame + `input_references` (her sheet, the line's audio as `audio_url`) | $0.25/s (5 s ≈ $1.27) |
| Cheaper tests of a Seedance shot | `seedance-2.6-flash`, or `seedance-2.5` with `draft: true` (480p) then `draft_job_id` to finish | check the quote |
| Talking head from a still + finished VO line | `veed-fabric-2.0` (image in `frame_images`, audio in `input_references`, `duration` = audio seconds) or `avatar_image_to_video_create` | check the quote |
| Voiceover | `generate_audio` model `eleven-v4`, voice from `tts_router_voices` family `eleven`; or Sume TTS (model left out) with a family `sonic` voice | ≈ $0.02 a line |
| Music bed | `generate_audio`, `payload.prompt` + `instrumental: true` + `duration_seconds` | ≈ $0.08 a minute |
| A song (Song format) | `generate_audio`, `payload.prompt` (style) + `payload.lyrics` + `vocal_gender: "female"`, `language: "en"` | ≈ $0.08 a take |

GPT Image at `medium` comes back 720×1280 for 9:16: right for a clip's first frame, but use `quality: "high"`
for a still that stays on screen in the final edit.

Ratios: 9:16 for VS, 4:5 for VM and VL (a still in `frame_images` sets the clip's shape). Always 720p unless the
editor names another size. Model ids change: if one is refused, `models_explore` (`action: "get"`) shows what it
takes, and `recommend` the current choices. Write the model ids that worked into `job.md`.

Voices: Lumin's speaker is a Black woman 35–60, warm and real, never announcer-polished. The `eleven` list is
short (Lily "Warm", Sarah "Soft", Rachel "Calm" fit best); `sonic` has more, search it with one or two words
(`southern`, `warm`, `storyteller`) and filter `gender: "female"`, `language: "en"`. Render the first line with 3
candidates for the editor to pick (3 × ≈ $0.02).

## Making and fetching

1. Send the create call (`generate_image` with `payload.n` for takes of one prompt; `generate_image_batch` /
   `generate_video_batch` / `generate_audio_batch` for 2–12 different requests in one go).
2. `jobs_wait` with the job ids and `include_results: true`; while `timed_out` is true, call it again with the
   pending ids (each call holds 55 s). Pictures take about 20 s, a 5 s Kling clip about 2–3 minutes (3 waits).
   `generate_image` answers with `response.data.request_id`, `generate_video` with `response.id`: both are the
   job id.
3. Download every result into the job folder with `curl -L -o`: stills → `stills/<shot>_<n>.png`, clips →
   `clips/<shot>.mp4`, voice → `vo/`, music and songs → `audio/`. Premiere and the scripts work from these local
   files; the Sume link goes in `job.md` beside each one.
4. Check every result as the step says (broll quality check, frames with `scripts/frames.sh`). A network timeout on
   a create can still have started the job: look in `jobs_list` before sending it again.

Sound effects: Sume has no SFX model. Prefer the clip's own sound; otherwise skip them or ask the editor to drop
them in Premiere. Don't generate clips just for their sound.

Sume's result links are public to anyone who has them: keep them in `job.md` and the chat, never post them
anywhere else.

## Never

- Before-and-after, regrowth or any result shown as real (kit rule 3). Product from `references/product/` photos only.
- A generation the editor hasn't seen the price of.
- `send_feedback`, sharing settings, deleting projects or generations, GPU machines, avatars, `execute_preset`.
