---
name: voice-music
description: Voiceover, voice picking, music beds and songs for Lumin ads, made on Sume. Use for "make the VO", "pick a voice", "change her voice", "add music", "BGM", "sound effects", "SFX", "make the song", "lyrics", or any audio generation or audio check.
---

# Voice and music

## Price first
Everything here is made on Sume (load the `sume` skill). Every paid generation: say what you'll make, how many
takes, and the price in dollars, then wait for "go". Full VO = at most 2 takes.

## Voiceover (Sume `generate_audio`)
1. Read the script and the speaker in `job.md`. Lumin's speaker is usually a Black woman 35–60
   speaking American English: warm, real, a bit tired or emotional, never announcer-polished.
   An industry-expose script may have a hairstylist or expert voice: confident, plain.
2. List voices with `tts_router_voices` (family `eleven` for model `eleven-v4`, or `sonic` for Sume TTS; filter
   `gender: "female"`, `language: "en"`), pick 3 candidates, render the first line with each. The editor picks.
3. Render the full script with the chosen voice (dialogue: one file per line, `vo/<scene>_<line>.mp3`),
   download into `vo/` named `<CODE>_<voice>_<take>.mp3`, and note the voice id in `job.md`.
4. Transcribe the result for word timings: `python3 scripts/transcribe.py vo/<file> --out transcript`.
5. Listen for problems in the transcript: wrong words, "Lumin" or "Root Revive" mispronounced,
   swallowed endings. Fix by re-rendering only that line and replacing it in the edit.

Pronunciation: "Lumin" = LOO-min. "Root Revive" = root re-VIVE. "CCCA" = see-see-see-AY.
Add others to `rules.md` as you meet them.

## Voice match (talking heads)
When a talking head has to say the VO in the chosen voice, don't change voices afterwards: make the talking head
from the VO line itself (`veed-fabric-2.0` or Seedance with the line as audio reference, see the `sume` skill).

## Sound effects
Sume has no sound-effect model. Keep the clip's own sound when it's clean; anything else (whoosh, pop, ding) is the
editor's in Premiere. Peak around −15 dBFS under speech.

## Music
Order: music goes in **after** the picture is locked, never inside B-roll clips.
On Sume: `generate_audio` with `payload.prompt` (mood, tempo, instruments), `instrumental: true` and
`duration_seconds` = the ad's length plus 5 s. Two takes at most, price first.

Mood by angle: personal story / transformation → soft piano or warm R&B instrumental, slow build;
industry expose → low, serious pulse; offer → light, upbeat, not cheesy. Nothing with vocals.

Check every music file: `python3 scripts/vocals_check.py <file>` must PASS (no vocals). Not installed: offer it once
(`bash scripts/start.sh vocals`, about 1 GB); if they'd rather not, ask them to listen for vocals and note that. If it fails,
use the `no_vocals.wav` it made, or make another take.

## Songs (the Song format, `playbook/formats/song.md`)
Here the song is the ad's voice, so the "nothing with vocals" rule doesn't apply.
1. Turn the approved script into lyrics: verses only, the story's lines nearly word for word, every
   product fact exact (name, two capsules, offer, guarantee). Save `audio/lyrics.txt` with each verse
   under a `[Verse]` tag; never `[Chorus]` (song models repeat chorus lines).
2. Style line: soul / R&B ballad, warm Black female lead vocal, vocals from the first second,
   no long intro, no rap. If the strategist gave a reference song, describe its feel in the style line.
3. Make it on Sume: `generate_audio` with `payload.prompt` = the style line, `payload.lyrics` = the lyrics,
   `vocal_gender: "female"`, `language: "en"`, `duration_seconds` when the model takes it. Price first, at most 2
   takes; save into `audio/`.
4. Transcribe the song (`scripts/transcribe.py`) for word timings: captions are the lyrics, and each
   shot is cut on its line. Check the transcript for wrong product words; a wrong word = new take.
5. Level the song like a VO (it is one): see below. No extra music bed.

## Levels (presets/audio.json)
VO is king: dialogue around −16 LUFS before the master; music bed 20–24 dB under the voice with a
2 s fade out; final master −14 LUFS integrated, true peak ≤ −1 dBTP (`scripts/loudness.py`).
