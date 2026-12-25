# Video Editor Studio OS (`video-editor-os-plugins`)

Public, secret-free **System Brain** mirror for **Video Editor Studio OS v2.2.0** (10 Slow English + 7 Faceless + Custom Channels).

## What's Included (System Brain ONLY)
- `plugins/video-editor-studio/` — `plugin.json`, `mcp_config.json`, `rules/AGENTS.md`, `skills/video-editor-os/`, `agents/01..05`, `guides/`, `channel_systems/`, `channels/*/style.md` & `lessons.md`, `motion_templates/`, `gui/`, `assets/`, `scripts/*.py`, `studio_gui.py`, `INSTALL_SYSTEM.bat`, `OPEN_VIDEO_EDITOR.bat`, `requirements.txt`.
- `scripts/auto_sync.py` — Two-Way SHA-256 sync + strict media/secret sanitizer + Importance Gate.
- `TEAM_SETUP.bat` — 1-click installer with automatic `D:\` fallback (`D:\Video_Editor_Studio\` else `%USERPROFILE%\Video_Editor_Studio\`) and Windows logon auto-pull task.

## Strictly Local-Only (NEVER Uploaded Here)
- Exported videos (`.mp4`, `.mov`, `.mkv`, `.webm`), raw clips, reference videos, images (`.png`, `.jpg`, `.webp`)
- Audio/music/SFX libraries (`Music_*`, `SFX/`, `.wav`, `.mp3`, `.flac`)
- Personal/runtime state (`workspace/`, `active_job.json`, `completed_history.json`, `editor_config.json`, `.env`, tokens, cookies)

## Quick Commands
```bat
REM 1) Startup Auto-Update (Zero GitHub Login Required)
python D:\Video_Editor_Studio\scripts\auto_sync.py --verify-and-pull

REM 2) Two-Way Team Push (Collaborators Only — auto pull --rebase first!)
python D:\Video_Editor_Studio\scripts\auto_sync.py --push "v2.2.1" "Short Roman Urdu fix summary" --author "YourName"
```
