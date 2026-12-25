"""Unified 17-Channel Registry (10 Slow English + 7 Faceless), Competitor URLs & Custom Channels."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parent.parent
CUSTOM_CHANNELS_FILE = STUDIO_ROOT / "workspace" / "custom_channels.json"
EDITOR_CONFIG_FILE = STUDIO_ROOT / "workspace" / "editor_config.json"

COMPETITOR_POOLS: dict[str, list[dict[str, str]]] = {
    "baby": [
        {"name": "CA Daily English", "url": "https://www.youtube.com/@CADailyEnglish/videos", "style": "Fast stakes, lively prop SFX, instant hook"},
        {"name": "DG Slow English", "url": "https://www.youtube.com/@DGSlowEnglish/videos", "style": "Uh-Oh -> Freeze -> Phew micro-suspense holds"},
        {"name": "Paper Slow English", "url": "https://www.youtube.com/@PaperSlowEnglish/videos", "style": "Playful reverse-psychology timing"},
        {"name": "Let's Talk English", "url": "https://www.youtube.com/@LetsTalkEnglish888/videos", "style": "Physical hazard contrast + visual proof"},
        {"name": "Milo's Story English", "url": "https://www.youtube.com/@MiloStoryEnglish888/videos", "style": "Chain reaction + STEM visual demo pacing"},
        {"name": "Grace Daily English", "url": "https://www.youtube.com/@GraceDailyEnglish/videos", "style": "5-scene mute-readable cold open"},
    ],
    "fam": [
        {"name": "Grace Daily English", "url": "https://www.youtube.com/@GraceDailyEnglish/videos", "style": "Warm sibling pacing + reaction holds"},
        {"name": "Family Story English", "url": "https://www.youtube.com/@FamilyStoryEnglish/videos", "style": "Emotional clarity + ECU clue holds"},
        {"name": "Slow English Stories (Pip & Lily)", "url": "https://www.youtube.com/@SlowEnglishStoriesFamily/videos", "style": "Sibling tension, proof reveal, clear A2 pauses"},
        {"name": "Learn With Parker", "url": "https://www.youtube.com/@LearnWithParkerFamily/videos", "style": "Steady conversational listening cadence"},
        {"name": "AJ Family English", "url": "https://www.youtube.com/@AJFamilyEnglish/videos", "style": "School & family sitcom rhythm"},
        {"name": "K4U Talk & Learn", "url": "https://www.youtube.com/@K4UTalk-and-Learn/videos", "style": "Clean phrase breathing gaps"},
        {"name": "Ana Daily English", "url": "https://www.youtube.com/@AnaDailyEnglishYT/videos", "style": "Soft domestic drama timing"},
        {"name": "Elisha English", "url": "https://www.youtube.com/@Elisha-v2g/videos", "style": "Natural everyday pacing"},
    ],
    "faceless": [
        {"name": "Born in Lore", "url": "https://www.youtube.com/@Borninlore/videos", "style": "Fast comic vector punch cuts (2.6s-4s)", "recommended_for": ["born_in_lore", "deep_dive_2d"]},
        {"name": "The Opening", "url": "https://www.youtube.com/@theopeningproject/videos", "style": "Slow warm atmospheric 6s crossfades", "recommended_for": ["the_opening"]},
        {"name": "Beyond the Blue", "url": "https://www.youtube.com/@OfficialBeyondTheBlue/videos", "style": "3s deep-sea documentary rotation", "recommended_for": ["beyond_the_blue"]},
        {"name": "Forgotten Fleet", "url": "https://www.youtube.com/@ForgottenFleet1/videos", "style": "Historical naval dissolve & vignette pacing", "recommended_for": ["forgotten_fleet"]},
        {"name": "Fatally Curious", "url": "https://www.youtube.com/@FatallyCurious/videos", "style": "3s tension documentary + risers", "recommended_for": ["fatally_curious"]},
        {"name": "Depth Theory", "url": "https://www.youtube.com/@depththeoryofficial/videos", "style": "Immersion survival cuts + danger holds", "recommended_for": ["depth_theory"]},
        {"name": "Deep Dive 2D", "url": "https://www.youtube.com/@DeepDive2D/videos", "style": "Word-synced 3s vector docu cuts", "recommended_for": ["deep_dive_2d", "born_in_lore"]},
    ],
}


def _se(
    key: str,
    name: str,
    folder: str,
    pool: str,
    clip_sec: float,
    xfade: str,
    xfade_dur: float,
    bgm_mood: str,
    motion: str,
    keywords: list[str],
    summary: str,
) -> dict[str, Any]:
    return {
        "key": key,
        "name": name,
        "folder": folder,
        "niche": "slow_english",
        "pool": pool,
        "handle": "",
        "requires_external_audio": False,
        "target_clip_seconds": clip_sec,
        "head_trim_sec": 0.12,
        "tail_trim_sec": 0.12,
        "xfade": xfade,
        "xfade_dur": xfade_dur,
        "motion_style": motion,
        "color_grade": "warm_clean",
        "bgm_mood": bgm_mood,
        "bgm_duck_db": -19.0,
        "competitors": COMPETITOR_POOLS[pool],
        "bible_file": "channel_systems/slow_english_presets.md",
        "keywords": keywords,
        "summary": summary,
    }


def _fl(
    key: str,
    name: str,
    folder: str,
    handle: str,
    clip_sec: float,
    xfade: str,
    xfade_dur: float,
    bgm_mood: str,
    motion: str,
    color_grade: str,
    keywords: list[str],
    summary: str,
) -> dict[str, Any]:
    return {
        "key": key,
        "name": name,
        "folder": folder,
        "niche": "faceless",
        "pool": "faceless",
        "handle": handle,
        "requires_external_audio": True,
        "target_clip_seconds": clip_sec,
        "head_trim_sec": 0.0,
        "tail_trim_sec": 0.0,
        "xfade": xfade,
        "xfade_dur": xfade_dur,
        "motion_style": motion,
        "color_grade": color_grade,
        "bgm_mood": bgm_mood,
        "bgm_duck_db": -20.0,
        "competitors": [c for c in COMPETITOR_POOLS["faceless"] if handle.lower() in c["url"].lower()] or COMPETITOR_POOLS["faceless"][:3],
        "bible_file": "channel_systems/faceless_presets.md",
        "keywords": keywords,
        "summary": summary,
    }


PRESET_CHANNELS: dict[str, dict[str, Any]] = {
    # 10 Slow English Channels
    "robert": _se("robert", "Robert Family (Slow English)", "Robert", "fam", 9.5, "dissolve", 0.25, "warm_acoustic", "subtle_zoom", ["robert", "scarlett", "steve", "bruno"], "Family/Emotional 10s sitcom pacing, warm dissolve & acoustic bed."),
    "jack": _se("jack", "Jack Family (Slow English)", "Jack_Family", "fam", 9.5, "smoothleft", 0.22, "warm_acoustic", "subtle_zoom", ["jack", "emma jack", "lily", "noah"], "Manhattan family emotional edit, crisp cut-on-action."),
    "carter": _se("carter", "Carter Family (Slow English)", "Carter_Family", "fam", 9.5, "fade", 0.30, "warm_piano", "slow_push", ["carter", "michael", "isabella", "barnaby"], "Heartfelt Miami family rhythm, soft piano BGM."),
    "andrew": _se("andrew", "Andrew Family (Slow English)", "Andrew_Family", "fam", 9.5, "slideleft", 0.22, "light_quirky", "subtle_zoom", ["andrew", "charlotte", "zoe", "team red"], "Sibling challenge & comedy pacing."),
    "tony_baby": _se("tony_baby", "Tony Baby (Slow English)", "Tony_Baby", "baby", 5.8, "dissolve", 0.18, "playful_quirky", "dynamic_kenburns", ["tony", "baby leo", "scarlet", "whiskers"], "Fast 6s toddler mischief edit + playful SFX."),
    "miller_baby": _se("miller_baby", "Miller Baby (Slow English)", "Miller_Baby", "baby", 5.8, "dissolve", 0.18, "playful_quirky", "dynamic_kenburns", ["miller baby", "mr. waffles", "henry", "biscuit"], "Fast 6s near-miss toddler comedy + pop SFX."),
    "miller_gvb": _se("miller_gvb", "Miller Good vs Bad (Slow English)", "Miller_Good_vs_Bad", "baby", 9.5, "wipeleft", 0.22, "cheerful_story", "subtle_zoom", ["good vs bad", "miller gvb"], "Crisp A/B contrast transitions."),
    "passion": _se("passion", "Passion Watson (Slow English)", "Passion_Watson", "baby", 9.5, "dissolve", 0.22, "light_playful", "subtle_zoom", ["passion", "watson", "charlie", "ben", "amy"], "Expressive toddler reaction holds."),
    "anna": _se("anna", "Anna Chen (Slow English)", "Anna_Chen", "baby", 9.5, "fade", 0.25, "calm_warm", "subtle_zoom", ["anna", "chen", "daisy", "sophie", "david"], "Porcelain-bright clean A1 pace + soft chimes."),
    "husky": _se("husky", "Husky Police (Slow English)", "Husky_Police", "baby", 9.5, "slideleft", 0.22, "upbeat_adventure", "dynamic_kenburns", ["husky", "police", "k9"], "Upbeat K9 rescue rhythm."),
    # 7 Faceless Channels
    "born_in_lore": _fl("born_in_lore", "Born in Lore (@Borninlore)", "Born_In_Lore", "@Borninlore", 3.5, "slideleft", 0.15, "dark_quirky_synth", "punch_zoom", "vibrant_clean", ["born in lore", "borninlore", "doom", "spartan", "chibi"], "Deadpan comic 2D lore cuts + punchy whoosh/pop SFX."),
    "the_opening": _fl("the_opening", "The Opening (@theopeningproject)", "The_Opening", "@theopeningproject", 6.0, "fade", 0.55, "ambient_minimal_piano", "slow_push", "warm_low_calm", ["the opening", "opening", "being born"], "Slow atmospheric 6s meditative cinema + warm crossfades."),
    "beyond_the_blue": _fl("beyond_the_blue", "Beyond the Blue (@OfficialBeyondTheBlue)", "Beyond_The_Blue", "@OfficialBeyondTheBlue", 3.0, "dissolve", 0.25, "deep_ambient_tension", "dynamic_kenburns", "cool_deep_blue", ["beyond the blue", "abyss", "ocean", "megalodon"], "Deep-sea 3s docu pacing + teal tone & sub-risers."),
    "forgotten_fleet": _fl("forgotten_fleet", "Forgotten Fleet (@ForgottenFleet1)", "Forgotten_Fleet", "@ForgottenFleet1", 3.5, "dissolve", 0.30, "solemn_orchestral", "slow_push", "archival_warm", ["forgotten fleet", "naval", "battleship", "destroyer"], "Naval archival vignette dissolve pacing."),
    "fatally_curious": _fl("fatally_curious", "Fatally Curious (@FatallyCurious)", "Fatally_Curious", "@FatallyCurious", 3.0, "fadefast", 0.20, "suspense_pulse", "dynamic_kenburns", "high_contrast", ["fatally curious", "hazard", "everest", "disaster"], "Extreme hazard 3s tension cuts + ticks/risers."),
    "depth_theory": _fl("depth_theory", "Depth Theory (@depththeoryofficial)", "Depth_Theory", "@depththeoryofficial", 3.0, "fadefast", 0.20, "dark_ambient_drone", "tension_push", "moody_slate", ["depth theory", "survival", "broken rule"], "2nd-person survival tension pacing."),
    "deep_dive_2d": _fl("deep_dive_2d", "Deep Dive 2D Director (@DeepDive2D)", "Deep_Dive_2D", "@DeepDive2D", 3.0, "wipeleft", 0.18, "rhythmic_docu_bed", "punch_zoom", "vibrant_clean", ["deep dive", "2d director", "3s"], "Word-synced 3s vector docu cadence."),
}


def load_all_channels() -> dict[str, dict[str, Any]]:
    channels = {k: dict(v) for k, v in PRESET_CHANNELS.items()}
    cfg = load_editor_config()
    custom_comps = cfg.get("custom_competitors", {})
    ref_videos = cfg.get("reference_videos", {})

    if CUSTOM_CHANNELS_FILE.exists():
        try:
            custom = json.loads(CUSTOM_CHANNELS_FILE.read_text(encoding="utf-8"))
            if isinstance(custom, dict):
                for k, v in custom.items():
                    channels[k] = v
        except Exception:
            pass

    for k, ch in channels.items():
        pool_key = ch.get("pool", "fam")
        pool_list = COMPETITOR_POOLS.get(pool_key, COMPETITOR_POOLS["fam"])
        if pool_key == "faceless":
            # Recommend the channel's own matching competitor + 1 top peer
            own = [c for c in pool_list if k in c.get("recommended_for", []) or (ch.get("handle") and ch["handle"].lower() in c["url"].lower())]
            peers = [c for c in pool_list if c not in own]
            top2 = (own + peers)[:2]
        else:
            top2 = list(pool_list[:2])
        ch["top_2_recommended"] = top2
        ch["all_competitors"] = pool_list
        ch["saved_custom_urls"] = custom_comps.get(k, [])
        ch["saved_reference_videos"] = ref_videos.get(k, [])
    return channels


def save_channel_references(channel_key: str, custom_urls: list[str], reference_videos: list[str]) -> dict[str, Any]:
    cfg = load_editor_config()
    cc = dict(cfg.get("custom_competitors", {}))
    rv = dict(cfg.get("reference_videos", {}))
    cc[channel_key] = [u.strip() for u in custom_urls if str(u).strip()]
    rv[channel_key] = [p.strip() for p in reference_videos if str(p).strip()]
    return save_editor_config({"custom_competitors": cc, "reference_videos": rv})


def load_editor_config(env_defaults: dict[str, str] | None = None) -> dict[str, Any]:
    defaults = env_defaults or {}
    cfg: dict[str, Any] = {
        "local_output_dir": defaults.get("LOCAL_OUTPUT_DIR", r"D:\Video_Editor_Studio_Exports"),
        "slow_english_music_dir": defaults.get("SLOW_ENGLISH_MUSIC_DIR", r"D:\Video_Editor_Assets\Music_Slow_English"),
        "faceless_music_dir": defaults.get("FACELESS_MUSIC_DIR", r"D:\Video_Editor_Assets\Music_Faceless"),
        "sfx_dir": defaults.get("SFX_DIR", r"D:\Video_Editor_Assets\SFX"),
        "custom_competitors": {},
        "reference_videos": {},
    }
    if EDITOR_CONFIG_FILE.exists():
        try:
            loaded = json.loads(EDITOR_CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg.update(loaded)
        except Exception:
            pass
    return cfg


def save_editor_config(updates: dict[str, Any], env_defaults: dict[str, str] | None = None) -> dict[str, Any]:
    cfg = load_editor_config(env_defaults)
    cfg.update({k: v for k, v in updates.items() if v is not None})
    EDITOR_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    EDITOR_CONFIG_FILE.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    return cfg


def save_custom_channel(
    name: str,
    niche: str = "slow_english",
    handle: str = "",
    target_clip_seconds: float = 6.0,
    xfade: str = "dissolve",
    bgm_mood: str = "warm_acoustic",
    competitor_urls: list[str] | None = None,
    notes: str = "",
) -> dict[str, Any]:
    slug = re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_") or "custom"
    key = f"custom_{slug}" if not slug.startswith("custom_") else slug
    folder = re.sub(r"[^A-Za-z0-9 _-]+", "", name.strip()).strip() or "Custom_Channel"
    is_faceless = niche == "faceless"

    bible_rel = f"channel_systems/custom/{key}.md"
    bible_path = STUDIO_ROOT / bible_rel
    bible_path.parent.mkdir(parents=True, exist_ok=True)
    bible_path.write_text(
        f"# {name} — Custom Video Editing Profile\n"
        f"- **Niche:** `{niche}`\n"
        f"- **Target Clip Length:** `{target_clip_seconds}s`\n"
        f"- **Transition:** `{xfade}`\n"
        f"- **BGM Mood:** `{bgm_mood}`\n"
        f"- **Editing Notes:**\n{notes.strip() or 'Keep clean rhythm and clear dialogue audio.'}\n",
        encoding="utf-8",
    )

    comps = [{"name": f"Competitor {i+1}", "url": u.strip(), "style": "Custom benchmark"} for i, u in enumerate(competitor_urls or []) if u.strip()]
    entry: dict[str, Any] = {
        "key": key,
        "name": name.strip(),
        "folder": folder,
        "niche": "faceless" if is_faceless else "slow_english",
        "pool": "faceless" if is_faceless else "fam",
        "handle": handle.strip(),
        "requires_external_audio": is_faceless,
        "target_clip_seconds": float(target_clip_seconds),
        "head_trim_sec": 0.0 if is_faceless else 0.12,
        "tail_trim_sec": 0.0 if is_faceless else 0.12,
        "xfade": xfade or "dissolve",
        "xfade_dur": 0.25,
        "motion_style": "dynamic_kenburns" if is_faceless else "subtle_zoom",
        "color_grade": "vibrant_clean" if is_faceless else "warm_clean",
        "bgm_mood": bgm_mood or "warm_acoustic",
        "bgm_duck_db": -20.0 if is_faceless else -19.0,
        "competitors": comps or COMPETITOR_POOLS["faceless" if is_faceless else "fam"][:3],
        "bible_file": bible_rel,
        "keywords": [name.strip().lower()],
        "summary": notes.strip() or f"Custom {niche} channel ({target_clip_seconds}s cuts).",
    }

    existing: dict[str, Any] = {}
    if CUSTOM_CHANNELS_FILE.exists():
        try:
            existing = json.loads(CUSTOM_CHANNELS_FILE.read_text(encoding="utf-8"))
        except Exception:
            existing = {}
    existing[key] = entry
    CUSTOM_CHANNELS_FILE.parent.mkdir(parents=True, exist_ok=True)
    CUSTOM_CHANNELS_FILE.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    return entry
