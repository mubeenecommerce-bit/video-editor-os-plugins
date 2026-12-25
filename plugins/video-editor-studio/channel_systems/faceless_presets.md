# FACELESS CHANNELS EDITING PRESETS (`faceless_presets.md`)

## 1. Core Workflow (Visual Clips + Separate Voiceover Audio)
- Measure exact Voiceover (VO) duration via `ffprobe` (+ Whisper segment timestamps when available).
- Distribute visual clips across the entire VO duration so total video matches VO end cleanly (zero frozen black tail, zero abrupt cut mid-sentence).
- Apply per-channel motion (`kenburns_in`, `kenburns_out`, `pan_left`, `pan_right`) so even static/slow Flow renders feel dynamic.
- Duck `FACELESS_MUSIC_DIR` music dynamically beneath the narration (`sidechaincompress` / `-20 dB` under voice).

## 2. Channel Editing Profiles
- **`born_in_lore` (`@Borninlore`):** Crisp `2.6s–4.5s` pacing, punchy `slideleft`/`fadefast` cuts (`0.15s`), subtle vibrance boost, bass-pop/whoosh on comic turns.
- **`the_opening` (`@theopeningproject`):** Slow meditative `6.0s` rhythm, `0.60s` warm crossfades (`fade`), subtle warm contrast, ambient piano/drone bed (`-22 dB`).
- **`beyond_the_blue` (`@OfficialBeyondTheBlue`):** `3.0s` underwater documentary pace, cool teal tone, smooth `dissolve` (`0.25s`), sub-riser/deep SFX.
- **`forgotten_fleet` (`@ForgottenFleet1`):** `3.5s` archival documentary cadence, slight vignette/historical warmth, stately dissolve cuts (`0.35s`).
- **`fatally_curious` (`@FatallyCurious`):** `3.0s` hazard docu rhythm, high contrast clarity, sharp cuts + tension riser/tick SFX.
- **`depth_theory` (`@depththeoryofficial`):** `3.0s` 2nd-person immersion, deliberate tension zooms, subtle low rumble bed.
- **`deep_dive_2d` (`@DeepDive2D`):** `3.0s` word-synced vector cuts, crisp sharpness + whoosh/pop transitions.
