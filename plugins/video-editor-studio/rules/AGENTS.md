# Video Editor Studio v2.2.0 — Static Workspace Rules (Keep Concise)

1. Talk to the user in friendly **Roman Urdu**. Write plans, JSON recipes, XML timelines, lesson entries, and technical reports in **pure English** (with **Roman Urdu meanings** inside Visual-vs-Narration audit tables!).
2. **Low-Token Sequential Mode (NO `/swarm` Default):** Process videos sequentially (`V01 -> V02 -> ...`) via Python/FFmpeg/local Whisper unless the user explicitly asks for `/swarm`.
3. **Compulsory Asset Gate, Zero-Token Skill Memory & Delta Learning (`skill_memory.json`):**
   - STOP and ask before editing if the active niche Music Folder has 0 real tracks, Faceless VO is missing, or a channel has `analyzed_refs_count == 0` (unless user explicitly writes `skip` / `allow_fallback_override=True`).
   - Already studied reference video (`sha256` / YT ID in `skill_memory.json`) => **0 tokens wasted**, reuse `style.md`.
   - New reference video => Delta Merge ONLY new patterns into `style.md` + `lessons.md` and reset timers (`>=14 days` or `>=10 videos` triggers refresh reminder).
4. **Visual-First Semantic Sync & Quarantine (Stop Blind Numbering!):**
   - Extract 15-clip 3-frame contact sheets (`batch_01.jpg`...), run pHash duplicate detection & Flow 3.1 glitch detection (`WHITE_WASH`, `SOLID_BLACK`, `UNEXPECTED_4GRID`), and inspect sequentially in 15-clip batches into `visual_manifest.json`.
   - Use **Strict ID-Lock (`SC_048`/`l048` ↔ `NAR_048`) + Semantic Auto-Heal Swap** with **Zero Cascade Shift** (missing slot #47 never shifts #48..#150!).
   - Apply **Eye-Lead Cut (`0.08–0.12s`)**, `initial_prompt` script anchor in Whisper, `word.start` overlay triggers, and output a Roman Urdu **Pre-Flight Human Mistake Report** before rendering!
5. **Anti-Freeze, Audio Protection, `-14 LUFS` Master & Crash Resume:**
   - Narration/dialogue stays clean & untouched (`0.15s` safety buffer on Slow English silence trims). Final master uses smooth attack/release ducking + `-14 LUFS / -1.0 dBTP` `loudnorm`.
   - Never leave dead `tpad` freezes on silent short clips/STILLs: use max `1.12x` `setpts` slowdown or subtle Ken Burns `zoompan`.
   - Wait for `document.fonts.ready` & reuse 1 Chromium instance per overlay batch. Keep `render_state.json` checkpoints for crash-proof resume. Always export Premiere/DaVinci `timeline.xml`.
6. **Independent `VERIFY VIDEO` Gate & Proof-Based Mastery Promotion (Agent 05):**
   - Never trust the editor's own QC blindly! Run `verify_final_video.py` (`gaps>1.5s`, `black>=0.3s`, `freeze>=2.0s`, `A/V drift>0.5s`, `stuck>10s` + `_sync_report.html`). Label uninspected frames **`CHECK NAHI HUA`** — never fake `HAAN`!
   - Log objective proof into `channels/<key>/proof_log.json` (Level 3 `Mastered` requires >=3 refs + 3 consecutive clean passes; failure resets `proof_streak=0` + logs lesson). Fix ONLY flagged scenes via `patch_recipe_scene`.
7. **Two-Way Team Auto-Sync & Importance Gate (`D:\Video_Editor_Studio\scripts\auto_sync.py`):**
   - Ignore trivial/local-only files (videos, audio, `active_job.json`, logs, configs).
   - Whenever an **important System Brain fix** is made (`.py`, `SKILL.md`, `AGENTS.md`, `editing_lessons.md`, `style.md`, `motion_templates/`), ask ONE quick confirmation in Roman Urdu: *"🔔 Important fix detect hui hai ([files]). Kya main isay GitHub + Google Drive (`01_SHARING_LATEST`) par push kar doon taake poori team ke paas auto-update chala jaye?"*
   - On approval, run `auto_sync.py --push "<ver>" "<summary>" --author "<name>"` (auto `git pull --rebase` first!) + replace `Video_Editor_OS_LATEST.zip` in Drive `01_SHARING_LATEST/`. On startup run `--verify-and-pull`.
