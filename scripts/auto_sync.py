"""Two-Way Team Auto-Sync & Zero-Clutter Backup Engine for Video Editor OS v2.2.

Features:
  - Strict LOCAL-ONLY filter: NEVER stages/uploads videos, audio, images, Music_*, SFX/,
    workspace/runtime state, .env, emails, tokens, or private Drive IDs!
  - Conflict-Safe Two-Way Push (`--push <ver> <summary> --author <name>`):
      Always runs `git pull --rebase origin main` before committing & pushing.
  - Zero-Login Startup Triple-Check (`--verify-and-pull` / `--pull`):
      Checks remote version.json + per-file SHA-256 (CRLF-normalized) and repairs drift.
  - Importance Gate (`--check-important`):
      Ignores trivial/local-only edits; flags real System Brain fixes (.py, SKILL.md,
      AGENTS.md, editing_lessons.md, style.md, motion_templates/, gui/).
  - Builds clean `Video_Editor_OS_LATEST.zip` + timestamped rollback ZIP (keeps last 3!).
"""

from __future__ import annotations

import argparse
import datetime
import getpass
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path


def _default_studio_root() -> Path:
    if Path("D:\\").exists():
        return Path(r"D:\Video_Editor_Studio")
    return Path.home() / "Video_Editor_Studio"


def _find_git() -> str | None:
    exe = shutil.which("git")
    if exe:
        return exe
    for cand in (
        r"C:\Program Files\Git\cmd\git.exe",
        r"C:\Program Files (x86)\Git\cmd\git.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Git\cmd\git.exe"),
    ):
        if Path(cand).is_file():
            return cand
    return None


STUDIO_ROOT = _default_studio_root()
REPO_DIR = STUDIO_ROOT / "github_sync_repo"
BACKUPS_DIR = STUDIO_ROOT / "backups"
CONFIG_DIR = STUDIO_ROOT / "config"
SYNC_CONFIG_PATH = CONFIG_DIR / "sync_config.json"
LOCAL_VERSION_PATH = STUDIO_ROOT / "version.json"
PLUGINS_ROOT = Path.home() / ".gemini" / "config" / "plugins"
PLUGIN_SRC = PLUGINS_ROOT / "video-editor-studio"
PLUGIN_NAME = "video-editor-studio"

INCLUDE_ROOT_FILES = {
    "plugin.json",
    "mcp_config.json",
    "requirements.txt",
    "INSTALL_SYSTEM.bat",
    "OPEN_VIDEO_EDITOR.bat",
    "studio_gui.py",
    "README_ROMAN_URDU_GUIDE.md",
    "COMMANDS.txt",
}

INCLUDE_SUBDIRS = (
    "gui",
    "assets",
    "rules",
    "skills",
    "agents",
    "guides",
    "channel_systems",
    "motion_templates",
    "scripts",
)

TEXT_EXTS = {".md", ".txt", ".json", ".py", ".bat", ".js", ".css", ".html", ".svg"}
FORBIDDEN_EXTS = {
    ".env", ".xlsx", ".xls", ".csv", ".db", ".sqlite",
    ".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v",
    ".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac",
    ".png", ".jpg", ".jpeg", ".webp", ".pem", ".key", ".pfx", ".zip",
}
FORBIDDEN_PARTS = {
    "__pycache__", "workspace", "_yt_cache", "inspections", "style_profiles",
    "transcripts", "backups", ".git", "node_modules", "Music_Slow_English",
    "Music_Faceless", "SFX", "Video_Editor_Studio_Exports", "Video_Editor_Assets",
}
FORBIDDEN_NAMES = {
    ".env", "active_job.json", "completed_history.json", "editor_config.json",
    "error_log.json", "render_state.json", "sync_config.json",
    "master_pillar_config.json", "cloud_backup_manifest.json",
}

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
GDOCS_URL_RE = re.compile(r"https://docs\.google\.com/(?:spreadsheets|document)/d/[A-Za-z0-9_\-]+[^\s\)\"`']*", re.I)
GDRIVE_URL_RE = re.compile(r"https://drive\.google\.com/drive/folders/[A-Za-z0-9_\-]+[^\s\)\"`']*", re.I)
PRIVATE_ID_LITERALS = [
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
    "<PRIVATE_DRIVE_ID>",
]
SECRET_PATTERNS = [
    re.compile(r"AIza[0-9A-Za-z\-_]{35}"),
    re.compile(r"ghp_[0-9A-Za-z]{36}"),
    re.compile(r"gho_[0-9A-Za-z]{36}"),
    re.compile(r"sk-[0-9A-Za-z]{32,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"arslanautomation9293@gmail\.com", re.I),
    re.compile(r"mubeenecommerce@gmail\.com", re.I),
]

IMPORTANT_TOKENS = (
    ".py", "SKILL.md", "AGENTS.md", "editing_lessons.md", "style.md",
    "lessons.md", "motion_templates/", "gui/", "channel_systems/", "guides/", "plugin.json",
)


def _norm_sha256_bytes(data: bytes, is_text: bool) -> str:
    if is_text:
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(data).hexdigest()


def _norm_sha256_file(path: Path) -> str:
    return _norm_sha256_bytes(path.read_bytes(), path.suffix.lower() in TEXT_EXTS)


def _sanitize_text(text: str) -> str:
    out = GDOCS_URL_RE.sub("<PRIVATE_GOOGLE_DOC_OR_SHEET_URL>", text)
    out = GDRIVE_URL_RE.sub("<PRIVATE_GOOGLE_DRIVE_FOLDER_URL>", out)
    out = EMAIL_RE.sub("<TEAM_EMAIL>", out)
    for pid in PRIVATE_ID_LITERALS:
        out = out.replace(pid, "<PRIVATE_DRIVE_ID>")
    return out


def _copy_sanitized(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() in TEXT_EXTS:
        clean = _sanitize_text(src.read_text(encoding="utf-8-sig", errors="replace"))
        dst.write_text(clean, encoding="utf-8", newline="\n")
    else:
        shutil.copy2(src, dst)


def _is_forbidden_path(p: Path) -> bool:
    if p.suffix.lower() in FORBIDDEN_EXTS:
        return True
    if p.name.lower() in FORBIDDEN_NAMES:
        return True
    if any(part in FORBIDDEN_PARTS or part.startswith("_backup_") for part in p.parts):
        return True
    return False


def stage_clean_repo() -> dict:
    dst_plugin = REPO_DIR / "plugins" / PLUGIN_NAME
    dst_scripts = REPO_DIR / "scripts"
    if dst_plugin.exists():
        shutil.rmtree(dst_plugin)
    dst_plugin.mkdir(parents=True, exist_ok=True)
    dst_scripts.mkdir(parents=True, exist_ok=True)

    count = 0
    # 1. Root allowed files
    for fname in sorted(INCLUDE_ROOT_FILES):
        src = PLUGIN_SRC / fname
        if src.is_file() and not _is_forbidden_path(src):
            _copy_sanitized(src, dst_plugin / fname)
            count += 1

    # 2. Allowed subdirectories (System Brain ONLY)
    for sub in INCLUDE_SUBDIRS:
        sdir = PLUGIN_SRC / sub
        if not sdir.is_dir():
            continue
        for src in sorted(sdir.rglob("*")):
            if not src.is_file() or _is_forbidden_path(src):
                continue
            rel = src.relative_to(PLUGIN_SRC)
            _copy_sanitized(src, dst_plugin / rel)
            count += 1

    # 3. Per-channel ONLY style.md & lessons.md (NEVER skill_memory.json/proof_log.json private run logs if excluded? Keep style.md + lessons.md!)
    ch_root = PLUGIN_SRC / "channels"
    if ch_root.is_dir():
        for src in sorted(ch_root.rglob("*")):
            if src.is_file() and src.name.lower() in ("style.md", "lessons.md"):
                rel = src.relative_to(PLUGIN_SRC)
                _copy_sanitized(src, dst_plugin / rel)
                count += 1

    # 4. Copy this auto_sync.py into repo scripts/
    self_src = STUDIO_ROOT / "scripts" / "auto_sync.py"
    if self_src.is_file():
        _copy_sanitized(self_src, dst_scripts / "auto_sync.py")
        count += 1

    return {"staged_files": count, "repo_dir": str(REPO_DIR)}


def build_sha256_manifest() -> dict[str, str]:
    manifest: dict[str, str] = {}
    for sub in ("plugins", "scripts"):
        base = REPO_DIR / sub
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and ".git" not in p.parts:
                rel = p.relative_to(REPO_DIR).as_posix()
                manifest[rel] = _norm_sha256_file(p)
    return manifest


def audit_public_repo() -> dict:
    issues: list[str] = []
    checked = 0
    for p in sorted(REPO_DIR.rglob("*")):
        if ".git" in p.parts or not p.is_file():
            continue
        checked += 1
        rel = p.relative_to(REPO_DIR)
        if p.name == ".gitignore":
            continue
        if _is_forbidden_path(rel):
            issues.append(f"FORBIDDEN LOCAL/MEDIA FILE: {rel}")
            continue
        if p.suffix.lower() in TEXT_EXTS:
            txt = p.read_text(encoding="utf-8-sig", errors="ignore")
            for pat in SECRET_PATTERNS:
                m = pat.search(txt)
                if m and p.name != "auto_sync.py":
                    issues.append(f"SECRET/PII MATCH in {rel}: {m.group(0)[:12]}...")
            for pid in PRIVATE_ID_LITERALS:
                if pid in txt and p.name != "auto_sync.py":
                    issues.append(f"PRIVATE DRIVE ID in {rel}")
    return {"passed": len(issues) == 0, "files_checked": checked, "issues": issues}


def create_latest_and_rollback_zips(version: str, keep_rollbacks: int = 3) -> dict:
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    latest_zip = BACKUPS_DIR / "Video_Editor_OS_LATEST.zip"
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_ver = re.sub(r"[^A-Za-z0-9._\-]", "_", version)
    rollback_zip = BACKUPS_DIR / f"Video_Editor_OS_Rollback_{safe_ver}_{ts}.zip"

    for target in (latest_zip, rollback_zip):
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(REPO_DIR.rglob("*")):
                if ".git" in p.parts or not p.is_file():
                    continue
                zf.write(p, arcname=p.relative_to(REPO_DIR).as_posix())

    # Keep only last N rollback ZIPs locally
    rbs = sorted(BACKUPS_DIR.glob("Video_Editor_OS_Rollback_*.zip"), key=lambda x: x.stat().st_mtime, reverse=True)
    for old in rbs[keep_rollbacks:]:
        old.unlink(missing_ok=True)

    return {
        "latest_zip": str(latest_zip),
        "latest_zip_bytes": latest_zip.stat().st_size,
        "rollback_zip": str(rollback_zip),
        "rollback_count_kept": min(len(rbs), keep_rollbacks),
    }


def _load_sync_config() -> dict:
    if SYNC_CONFIG_PATH.exists():
        return json.loads(SYNC_CONFIG_PATH.read_text(encoding="utf-8-sig"))
    return {
        "repo_name": "video-editor-os-plugins",
        "repo_url": "https://github.com/mubeenecommerce-bit/video-editor-os-plugins",
        "raw_version_url": "https://raw.githubusercontent.com/mubeenecommerce-bit/video-editor-os-plugins/main/version.json",
        "repo_zip_url": "https://github.com/mubeenecommerce-bit/video-editor-os-plugins/archive/refs/heads/main.zip",
    }


def _is_owner_master_pc() -> bool:
    return (CONFIG_DIR / "owner_lock.json").exists() and (REPO_DIR / ".git").exists()


def _rel_to_local_dest(rel: str) -> Path | None:
    if rel.startswith("plugins/"):
        return PLUGINS_ROOT / rel[len("plugins/"):]
    if rel.startswith("scripts/"):
        return STUDIO_ROOT / rel
    return None


def check_important_changes() -> dict:
    """Importance Gate: detect if REAL System Brain files differ from remote/staged version.json."""
    stage_clean_repo()
    cur = build_sha256_manifest()
    base: dict[str, str] = {}
    if LOCAL_VERSION_PATH.is_file():
        try:
            base = json.loads(LOCAL_VERSION_PATH.read_text(encoding="utf-8-sig")).get("files_sha256", {})
        except Exception:
            base = {}
    changed = [rel for rel, h in cur.items() if base.get(rel) != h]
    important = [r for r in changed if any(tok in r for tok in IMPORTANT_TOKENS)]
    prompt_msg = ""
    if important:
        sample = ", ".join(Path(x).name for x in important[:5])
        prompt_msg = (
            f"🔔 Important fix detect hui hai ({sample}). "
            "Kya main isay GitHub + Google Drive (`01_SHARING_LATEST`) par push kar doon "
            "taake poori team ke paas auto-update chala jaye?"
        )
    return {
        "has_important_changes": len(important) > 0,
        "important_files": important,
        "all_changed_count": len(changed),
        "prompt_roman_urdu": prompt_msg,
    }


def push_update(version: str, summary: str, author: str = "") -> dict:
    author_name = (author or os.getenv("VE_AUTHOR") or getpass.getuser() or "Team").strip()
    git_exe = _find_git()
    rebase_msg = "skipped (no .git)"
    if git_exe and (REPO_DIR / ".git").exists():
        # Conflict-Safe Two-Way Sync: ALWAYS pull --rebase origin main FIRST!
        rem = subprocess.run([git_exe, "-C", str(REPO_DIR), "remote"], capture_output=True, text=True)
        if "origin" in (rem.stdout or ""):
            rb = subprocess.run([git_exe, "-C", str(REPO_DIR), "pull", "--rebase", "origin", "main"], capture_output=True, text=True)
            rebase_msg = "rebased OK" if rb.returncode == 0 else f"rebase note: {(rb.stderr or rb.stdout).strip()[:200]}"

    stage = stage_clean_repo()
    files_sha256 = build_sha256_manifest()
    ver_obj = {
        "repo_name": _load_sync_config().get("repo_name", "video-editor-os-plugins"),
        "current_version": version,
        "updated_at": datetime.date.today().isoformat(),
        "updated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "author": author_name,
        "changelog_roman_urdu": summary,
        "file_count": len(files_sha256),
        "files_sha256": files_sha256,
    }
    (REPO_DIR / "version.json").write_text(json.dumps(ver_obj, indent=2), encoding="utf-8", newline="\n")
    LOCAL_VERSION_PATH.write_text(json.dumps(ver_obj, indent=2), encoding="utf-8", newline="\n")

    audit = audit_public_repo()
    if not audit["passed"]:
        raise RuntimeError(f"SECURITY/MEDIA AUDIT BLOCKED PUSH: {audit['issues']}")

    zips = create_latest_and_rollback_zips(version)
    pushed = False
    git_msg = "git not found or remote not configured"
    if git_exe and (REPO_DIR / ".git").exists():
        subprocess.run([git_exe, "-C", str(REPO_DIR), "add", "."], check=True)
        diff = subprocess.run([git_exe, "-C", str(REPO_DIR), "status", "--porcelain"], capture_output=True, text=True)
        if diff.stdout.strip():
            subprocess.run([git_exe, "-C", str(REPO_DIR), "commit", "-m", f"{version} ({author_name}): {summary}"], check=True)
        res = subprocess.run([git_exe, "-C", str(REPO_DIR), "push", "-u", "origin", "main"], capture_output=True, text=True)
        pushed = res.returncode == 0
        git_msg = "pushed to origin/main" if pushed else (res.stderr.strip() or res.stdout.strip())

    return {
        "author": author_name,
        "version": version,
        "rebase_status": rebase_msg,
        "stage": stage,
        "audit": audit,
        "sha256_manifest_count": len(files_sha256),
        **zips,
        "git_pushed": pushed,
        "git_status": git_msg,
    }


def verify_and_pull() -> int:
    cfg = _load_sync_config()
    raw_url = cfg.get("raw_version_url", "")
    zip_url = cfg.get("repo_zip_url", "")
    if not raw_url or not zip_url or "TBD" in raw_url:
        print("INFO: Public GitHub URL not configured yet in config/sync_config.json.")
        return 0

    local_ver = "v0.0.0"
    if LOCAL_VERSION_PATH.exists():
        try:
            local_ver = json.loads(LOCAL_VERSION_PATH.read_text(encoding="utf-8-sig")).get("current_version", "v0.0.0")
        except Exception:
            local_ver = "v0.0.0"

    with urllib.request.urlopen(raw_url, timeout=15) as resp:
        remote = json.loads(resp.read().decode("utf-8"))
    remote_ver = remote.get("current_version", "v0.0.0")
    changelog = remote.get("changelog_roman_urdu", "")
    author = remote.get("author", "Team")
    remote_manifest: dict[str, str] = remote.get("files_sha256", {})

    version_match = (local_ver == remote_ver)
    is_owner = _is_owner_master_pc()
    mismatched: list[str] = []
    for rel, expected_sha in remote_manifest.items():
        if is_owner:
            target = REPO_DIR / rel
            if not target.exists() or _norm_sha256_file(target) != expected_sha:
                mismatched.append(rel)
        else:
            dest = _rel_to_local_dest(rel)
            if dest is None:
                continue
            if not dest.exists() or _norm_sha256_file(dest) != expected_sha:
                mismatched.append(rel)

    total_files = len(remote_manifest)
    if version_match and not mismatched:
        print(f"OK: TRIPLE-CHECK PASSED ({remote_ver} by {author} | {total_files}/{total_files} files SHA-256 verified | Ready!)")
        return 0

    if is_owner:
        print(f"WARN: OWNER DRIFT DETECTED (local={local_ver}, remote={remote_ver}, mismatched={len(mismatched)}: {mismatched[:5]}). Run --push to publish.")
        return 0

    with urllib.request.urlopen(zip_url, timeout=60) as resp:
        data = resp.read()
    updated_count = 0
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        root_prefix = zf.namelist()[0].split("/")[0] + "/"
        for member in zf.infolist():
            if member.is_dir():
                continue
            rel = member.filename[len(root_prefix):] if member.filename.startswith(root_prefix) else member.filename
            if rel == "version.json":
                LOCAL_VERSION_PATH.parent.mkdir(parents=True, exist_ok=True)
                LOCAL_VERSION_PATH.write_bytes(zf.read(member))
                continue
            dest = _rel_to_local_dest(rel)
            if dest is None or _is_forbidden_path(dest):
                continue
            if (not version_match) or (rel in mismatched) or (not dest.exists()):
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(zf.read(member))
                updated_count += 1

    print("=" * 72)
    print(f"AUTO-UPDATED: {local_ver} -> {remote_ver} by {author} ({updated_count} files updated/repaired).")
    if changelog:
        print(f"Nayi Changes: {changelog}")
    print("=" * 72)
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Video Editor OS Two-Way Auto-Sync & Backup Engine v2.2")
    parser.add_argument("--stage", action="store_true")
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--check-important", action="store_true")
    parser.add_argument("--push", nargs=2, metavar=("VERSION", "SUMMARY"))
    parser.add_argument("--author", default="", help="Author name for Two-Way Team Push")
    parser.add_argument("--pull", action="store_true")
    parser.add_argument("--verify-and-pull", action="store_true")
    args = parser.parse_args()

    try:
        if args.stage:
            st = stage_clean_repo()
            au = audit_public_repo()
            print(json.dumps({"stage": st, "audit": au}, indent=2, ensure_ascii=False))
            sys.exit(0 if au["passed"] else 1)
        if args.audit:
            au = audit_public_repo()
            print(json.dumps(au, indent=2, ensure_ascii=False))
            sys.exit(0 if au["passed"] else 1)
        if args.check_important:
            print(json.dumps(check_important_changes(), indent=2, ensure_ascii=False))
            return
        if args.push:
            res = push_update(args.push[0], args.push[1], author=args.author)
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return
        if args.pull or args.verify_and_pull:
            sys.exit(verify_and_pull())
        parser.print_help()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
