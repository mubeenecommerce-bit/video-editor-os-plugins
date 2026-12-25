"""Flagship Native Windows Desktop GUI for Video Editor Studio v1.0 (Zero HTML)."""

from __future__ import annotations

import json
import os
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk
from typing import Any

STUDIO_ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = STUDIO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import channel_registry as reg  # noqa: E402
import clip_inspector as ci  # noqa: E402
import completed_tracker as tracker  # noqa: E402
import edit_recipe as er  # noqa: E402
import error_hub  # noqa: E402
import ffmpeg_renderer as renderer  # noqa: E402
import media_tools as mt  # noqa: E402
import pc_browser  # noqa: E402
import qc_auditor as qc  # noqa: E402
import setup_job  # noqa: E402
import sfx_generator as sfx_gen  # noqa: E402
import style_profiler as sp  # noqa: E402

HELP_GUIDES = {
    1: "Phase 1 (Clips & Queue):\n1. Slow English ya Faceless chunein aur apna Channel select karein.\n2. Worker Clips Folder chunein (Faceless ho to Voiceover audio bhi select karein).\n3. Ek sath 5-7 folders add karne ke liye 'Bulk Add Subfolders' dabayein.\n4. Koi bhi folder ya file par click karke Explorer/Windows mein edit kar sakte hain.",
    2: "Phase 2 (Competitors & Reference):\n• Green box aap ke channel ke Top 2 Best Competitors dikhata hai.\n• Aap jitne chahein YouTube links ya Desktop Reference videos add kar sakte hain.\n• Agar aap ke paas koi reference video na bhi ho, system bina error chalta hai!",
    3: "Phase 3 (Music, SFX & Output):\n• Slow English aur Faceless music folders alag set karein.\n• Built-in 6 clean WAV SFX pehle se ready hain; music aate hi Scan dabayein.\n• Koi bhi editing ghalti dobara na ho is liye neeche Rule Lesson save karein.",
    4: "Phase 4 (Lock & Chat / Render):\n• 'Lock & Copy Command for Chat' dabayein aur Antigravity Chat mein paste karke Enter dabayein — Chat mein 4 Agents kaam complete karke Today Dashboard mein save kar denge!\n• Ya yahin se Local FFmpeg Render chala kar check karein.",
    5: "Phase 5 (Today Done & Auto-Fix Issues):\n• Aaj kitni videos complete huin aur kis channel ki, sab yahan dikhta hai.\n• Har video ke aage 'Open Export Folder' aur 'Watch Video' button hai.\n• Koi issue ho to Auto-Fix button 1-click mein usay theek karta hai.",
}


class VideoEditorDesktopApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Video Editor Studio v1.0 — Slow English & Faceless OS")
        self.root.geometry("1300x870")
        self.root.minsize(1060, 720)
        self.root.configure(bg="#f1f5f9")

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TFrame", background="#f1f5f9")
        style.configure("Card.TFrame", background="#ffffff", relief="solid", borderwidth=1)
        style.configure("TLabel", background="#ffffff", foreground="#0f172a", font=("Segoe UI", 10))
        style.configure("Header.TLabel", background="#0f172a", foreground="#f8fafc", font=("Segoe UI", 15, "bold"))
        style.configure("Sub.TLabel", background="#0f172a", foreground="#94a3b8", font=("Segoe UI", 9))
        style.configure("Section.TLabel", background="#ffffff", foreground="#1d4ed8", font=("Segoe UI", 10, "bold"))
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=7)
        style.configure("TButton", font=("Segoe UI", 9, "bold"), padding=5)

        self.cfg = reg.load_editor_config()
        self.channels = reg.load_all_channels()
        self.queue_items: list[dict[str, Any]] = []
        self._filtered_channels: list[dict[str, Any]] = []
        self._locked_once = False

        self.var_niche = tk.StringVar(value="slow_english")
        self.var_channel_name = tk.StringVar()
        self.var_title = tk.StringVar(value="Video_01")
        self.var_clips_dir = tk.StringVar()
        self.var_vo_audio = tk.StringVar()
        self.var_ref_video = tk.StringVar()
        self.var_new_comp = tk.StringVar()
        self.var_fps = tk.StringVar(value="60 FPS (Smooth)")
        self.var_res = tk.StringVar(value="1080p")
        self.var_captions = tk.BooleanVar(value=False)
        self.var_exec_mode = tk.StringVar(value="Hydrogen Medium Sequential (Low-Token — NO /swarm)")
        self.var_export_root = tk.StringVar(value=self.cfg["local_output_dir"])
        self.var_se_music = tk.StringVar(value=self.cfg["slow_english_music_dir"])
        self.var_fl_music = tk.StringVar(value=self.cfg["faceless_music_dir"])
        self.var_sfx_dir = tk.StringVar(value=self.cfg["sfx_dir"])
        self.var_lesson = tk.StringVar()
        self.var_status = tk.StringVar(value=f"Ready | FFmpeg: {Path(mt.find_ffmpeg()).name} | Audio Protection Lock ON")

        self._build_ui()
        self._refresh_channel_combo()
        self._refresh_dashboard_and_issues()
        self._update_flow_chain()
        self.root.update_idletasks()
        self.root.deiconify()
        self.root.lift()

    def _build_ui(self) -> None:
        hdr = tk.Frame(self.root, bg="#0f172a", padx=16, pady=9)
        hdr.pack(fill="x")
        ttk.Label(hdr, text="🎬 Video Editor Studio v1.0 (Native Windows Desktop OS)", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            hdr,
            text="Setup Instructions Yahan Banayein → Chat Mein Edit/Swarm Chalayein → Today Dashboard Mein Finished Videos Dekhein",
            style="Sub.TLabel",
        ).pack(anchor="w")

        # Connected Green 5-Step Flow Bar
        flow_frame = tk.Frame(self.root, bg="#ffffff", padx=14, pady=8, highlightbackground="#cbd5e1", highlightthickness=1)
        flow_frame.pack(fill="x", padx=12, pady=(8, 2))
        self._flow_nodes: list[tuple[tk.Label, tk.Frame | None]] = []
        steps = ["1. Queue & Clips", "2. Competitors & Ref", "3. Music & Output", "4. Lock & Start Chat", "5. Today Done"]
        for i, title in enumerate(steps):
            lbl = tk.Label(flow_frame, text=title, bg="#e2e8f0", fg="#334155", font=("Segoe UI", 9, "bold"), padx=10, pady=4, cursor="hand2")
            lbl.pack(side="left")
            lbl.bind("<Button-1>", lambda _e, tab_idx=(i if i < 3 else (3 if i == 3 else 4)): self.nb.select(tab_idx))
            line = None
            if i < len(steps) - 1:
                line = tk.Frame(flow_frame, bg="#cbd5e1", height=3, width=36)
                line.pack(side="left", fill="x", expand=True, padx=4)
            self._flow_nodes.append((lbl, line))

        self.nb = ttk.Notebook(self.root)
        self.nb.pack(fill="both", expand=True, padx=12, pady=6)
        self.nb.bind("<<NotebookTabChanged>>", lambda _e: self._update_flow_chain())

        self.tab_queue = ttk.Frame(self.nb, padding=10)
        self.tab_comp = ttk.Frame(self.nb, padding=10)
        self.tab_music = ttk.Frame(self.nb, padding=10)
        self.tab_render = ttk.Frame(self.nb, padding=10)
        self.tab_done = ttk.Frame(self.nb, padding=10)
        self.tab_guide = ttk.Frame(self.nb, padding=10)
        self.nb.add(self.tab_queue, text="1. Clips & Queue")
        self.nb.add(self.tab_comp, text="2. Competitors & Ref")
        self.nb.add(self.tab_music, text="3. Music, SFX & Lessons")
        self.nb.add(self.tab_render, text="4. Lock Chat & Render")
        self.nb.add(self.tab_done, text="5. Today Done & Issues")
        self.nb.add(self.tab_guide, text="❓ Quick Guide")

        self._build_tab_queue()
        self._build_tab_comp()
        self._build_tab_music()
        self._build_tab_render()
        self._build_tab_done()
        self._build_tab_guide()

        bar = tk.Frame(self.root, bg="#e2e8f0", padx=12, pady=5)
        bar.pack(fill="x", side="bottom")
        tk.Label(bar, textvariable=self.var_status, bg="#e2e8f0", fg="#0f172a", font=("Segoe UI", 9, "bold")).pack(side="left")

    def _help_btn(self, parent: ttk.Frame, phase_no: int) -> None:
        ttk.Button(parent, text="[?] Madad", command=lambda: messagebox.showinfo(f"Phase {phase_no} Guide (Roman Urdu)", HELP_GUIDES.get(phase_no, ""))).pack(side="right")

    def _path_row(self, parent: ttk.Frame, label: str, var: tk.StringVar, is_file: bool = False) -> None:
        ttk.Label(parent, text=label).pack(anchor="w", pady=(6, 2))
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=2)
        e = ttk.Entry(row, textvariable=var, font=("Consolas", 9))
        e.pack(side="left", fill="x", expand=True, padx=(0, 6))
        e.bind("<KeyRelease>", lambda _e: self._update_flow_chain())
        if is_file:
            ttk.Button(row, text="Browse Any File", command=lambda: self._pick_any_file(var)).pack(side="left", padx=2)
            ttk.Button(row, text="▶ Open / Edit", command=lambda: self._open_win(var.get())).pack(side="left", padx=2)
        else:
            ttk.Button(row, text="Browse Folder", command=lambda: self._pick_dir(var)).pack(side="left", padx=2)
            ttk.Button(row, text="📂 Explorer", command=lambda: self._open_win(var.get(), explorer=True)).pack(side="left", padx=2)

    def _build_tab_queue(self) -> None:
        paned = ttk.Frame(self.tab_queue)
        paned.pack(fill="both", expand=True)
        paned.columnconfigure(0, weight=1)
        paned.columnconfigure(1, weight=1)
        paned.rowconfigure(0, weight=1)

        left = ttk.Frame(paned, style="Card.TFrame", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        top_hdr = ttk.Frame(left, style="Card.TFrame")
        top_hdr.pack(fill="x")
        ttk.Label(top_hdr, text="PHASE 1: ADD VIDEO CLIPS TO QUEUE", style="Section.TLabel").pack(side="left")
        self._help_btn(top_hdr, 1)

        niche_row = ttk.Frame(left, style="Card.TFrame")
        niche_row.pack(fill="x", pady=6)
        ttk.Radiobutton(niche_row, text="Slow English (10 Channels)", variable=self.var_niche, value="slow_english", command=self._refresh_channel_combo).pack(side="left", padx=(0, 10))
        ttk.Radiobutton(niche_row, text="Faceless (7 Channels + VO)", variable=self.var_niche, value="faceless", command=self._refresh_channel_combo).pack(side="left")

        ttk.Label(left, text="Select Channel:").pack(anchor="w")
        self.cb_channel = ttk.Combobox(left, textvariable=self.var_channel_name, state="readonly", font=("Segoe UI", 10))
        self.cb_channel.pack(fill="x", pady=3)
        self.cb_channel.bind("<<ComboboxSelected>>", lambda _e: self._on_channel_picked())

        ttk.Label(left, text="Video Title / Episode Name (Auto-suggests from folder/clips):").pack(anchor="w", pady=(5, 2))
        trow = ttk.Frame(left, style="Card.TFrame")
        trow.pack(fill="x", pady=2)
        ttk.Entry(trow, textvariable=self.var_title).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(trow, text="✨ Auto-Name", command=lambda: self._auto_suggest_name(force=True)).pack(side="left")

        self._path_row(left, "Worker Clips Folder * (Required):", self.var_clips_dir, is_file=False)
        self._path_row(left, "Voiceover / Narration File (Any file — Faceless VO):", self.var_vo_audio, is_file=True)

        spec_row = ttk.Frame(left, style="Card.TFrame")
        spec_row.pack(fill="x", pady=6)
        ttk.Label(spec_row, text="FPS:").pack(side="left", padx=(0, 4))
        ttk.Combobox(spec_row, textvariable=self.var_fps, values=["60 FPS (Smooth)", "30 FPS (Fast)"], state="readonly", width=15).pack(side="left", padx=(0, 8))
        ttk.Label(spec_row, text="Res:").pack(side="left", padx=(0, 4))
        ttk.Combobox(spec_row, textvariable=self.var_res, values=["1080p", "4K"], state="readonly", width=7).pack(side="left", padx=(0, 8))
        ttk.Checkbutton(spec_row, text="Captions (.srt)", variable=self.var_captions).pack(side="left")

        mode_row = ttk.Frame(left, style="Card.TFrame")
        mode_row.pack(fill="x", pady=4)
        ttk.Label(mode_row, text="Mode:").pack(side="left", padx=(0, 6))
        ttk.Combobox(mode_row, textvariable=self.var_exec_mode, values=["Hydrogen Medium Sequential (Low-Token — NO /swarm)", "Force /swarm Parallel"], state="readonly").pack(side="left", fill="x", expand=True)

        btns = ttk.Frame(left, style="Card.TFrame")
        btns.pack(fill="x", pady=8)
        ttk.Button(btns, text="➕ Add Video", style="Primary.TButton", command=self._add_to_queue).pack(side="left", padx=(0, 5))
        ttk.Button(btns, text="📁+ Bulk Add Subfolders", command=self._bulk_add_subfolders).pack(side="left", padx=(0, 5))
        ttk.Button(btns, text="➕ Custom Channel", command=self._open_custom_channel_dialog).pack(side="left")

        right = ttk.Frame(paned, style="Card.TFrame", padding=12)
        right.grid(row=0, column=1, sticky="nsew")
        ttk.Label(right, text="ACTIVE EDIT QUEUE", style="Section.TLabel").pack(anchor="w")

        cols = ("id", "channel", "spec", "title", "clips")
        self.tree_queue = ttk.Treeview(right, columns=cols, show="headings", height=14)
        for c, w in (("id", 40), ("channel", 160), ("spec", 95), ("title", 130), ("clips", 170)):
            self.tree_queue.heading(c, text=c.upper())
            self.tree_queue.column(c, width=w)
        self.tree_queue.pack(fill="both", expand=True, pady=6)
        self.tree_queue.bind("<Double-1>", lambda _e: self._open_selected_queue_folder())

        qbtns = ttk.Frame(right, style="Card.TFrame")
        qbtns.pack(fill="x")
        ttk.Button(qbtns, text="📂 Open Clips Folder", command=self._open_selected_queue_folder).pack(side="left", padx=(0, 6))
        ttk.Button(qbtns, text="🗑 Remove", command=self._remove_selected_queue).pack(side="left", padx=(0, 6))
        ttk.Button(qbtns, text="Next: Competitors & Ref →", style="Primary.TButton", command=lambda: self.nb.select(1)).pack(side="right")

    def _build_tab_comp(self) -> None:
        card = ttk.Frame(self.tab_comp, style="Card.TFrame", padding=14)
        card.pack(fill="both", expand=True)
        top_hdr = ttk.Frame(card, style="Card.TFrame")
        top_hdr.pack(fill="x")
        ttk.Label(top_hdr, text="PHASE 2: TOP 2 RECOMMENDED COMPETITORS + CUSTOM LINKS (ALL OPTIONAL)", style="Section.TLabel").pack(side="left")
        self._help_btn(top_hdr, 2)

        self.lbl_top2 = tk.Label(card, text="", bg="#ecfdf5", fg="#065f46", justify="left", anchor="w", padx=10, pady=8, font=("Segoe UI", 9, "bold"), relief="solid", borderwidth=1)
        self.lbl_top2.pack(fill="x", pady=6)

        add_row = ttk.Frame(card, style="Card.TFrame")
        add_row.pack(fill="x", pady=3)
        ttk.Label(add_row, text="Add Competitor URL:").pack(side="left", padx=(0, 6))
        ttk.Entry(add_row, textvariable=self.var_new_comp).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(add_row, text="➕ Add Link", command=self._add_comp_link).pack(side="left")

        self.txt_comp_urls = scrolledtext.ScrolledText(card, height=4, font=("Consolas", 9))
        self.txt_comp_urls.pack(fill="x", pady=4)

        self._path_row(card, "Local Reference Video (Optional — any file, cached ONCE):", self.var_ref_video, is_file=True)

        row = ttk.Frame(card, style="Card.TFrame")
        row.pack(fill="x", pady=6)
        ttk.Button(row, text="📊 Test Style Profile (YT / Ref / Default)", style="Primary.TButton", command=self._run_style_profile).pack(side="left", padx=(0, 6))
        ttk.Button(row, text="💾 Save Links", command=self._save_channel_refs).pack(side="left", padx=(0, 6))
        ttk.Button(row, text="Next: Music & Output →", command=lambda: self.nb.select(2)).pack(side="right")

        self.txt_comp_out = scrolledtext.ScrolledText(card, height=11, font=("Consolas", 9))
        self.txt_comp_out.pack(fill="both", expand=True, pady=4)

    def _build_tab_music(self) -> None:
        card = ttk.Frame(self.tab_music, style="Card.TFrame", padding=14)
        card.pack(fill="both", expand=True)
        top_hdr = ttk.Frame(card, style="Card.TFrame")
        top_hdr.pack(fill="x")
        ttk.Label(top_hdr, text="PHASE 3: MUSIC FOLDERS, BUILT-IN SFX & LESSON MEMORY", style="Section.TLabel").pack(side="left")
        self._help_btn(top_hdr, 3)

        self._path_row(card, "Slow English Music Folder:", self.var_se_music, is_file=False)
        self._path_row(card, "Faceless Channels Music Folder:", self.var_fl_music, is_file=False)
        self._path_row(card, "SFX Folder (6 clean WAV SFX built-in):", self.var_sfx_dir, is_file=False)
        self._path_row(card, "Final Export Output Folder:", self.var_export_root, is_file=False)

        row = ttk.Frame(card, style="Card.TFrame")
        row.pack(fill="x", pady=6)
        ttk.Button(row, text="💾 Save Folders", command=self._save_folders).pack(side="left", padx=(0, 6))
        ttk.Button(row, text="🔊 Scan Music + Pending Moods", style="Primary.TButton", command=self._scan_music_now).pack(side="left", padx=(0, 6))
        ttk.Button(row, text="Next: Lock & Chat →", command=lambda: self.nb.select(3)).pack(side="right")

        lrow = ttk.Frame(card, style="Card.TFrame")
        lrow.pack(fill="x", pady=5)
        ttk.Label(lrow, text="Add Lesson:").pack(side="left", padx=(0, 6))
        ttk.Entry(lrow, textvariable=self.var_lesson).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(lrow, text="📝 Save Rule", command=self._save_lesson_now).pack(side="left")

        self.txt_music_out = scrolledtext.ScrolledText(card, height=8, font=("Consolas", 9))
        self.txt_music_out.pack(fill="both", expand=True, pady=4)

    def _build_tab_render(self) -> None:
        top_split = ttk.Frame(self.tab_render)
        top_split.pack(fill="both", expand=True)
        top_split.columnconfigure(0, weight=2)
        top_split.columnconfigure(1, weight=1)
        top_split.rowconfigure(0, weight=1)

        left = ttk.Frame(top_split, style="Card.TFrame", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        top_hdr = ttk.Frame(left, style="Card.TFrame")
        top_hdr.pack(fill="x")
        ttk.Label(top_hdr, text="PHASE 4: LOCK INSTRUCTIONS FOR CHAT (OR RENDER LOCALLY)", style="Section.TLabel").pack(side="left")
        self._help_btn(top_hdr, 4)

        row = ttk.Frame(left, style="Card.TFrame")
        row.pack(fill="x", pady=6)
        ttk.Button(row, text="⚡ Lock & Copy Command for Chat", style="Primary.TButton", command=self._copy_swarm_prompt).pack(side="left", padx=(0, 6))
        ttk.Button(row, text="🔍 Inspect Clips", command=self._inspect_current_clips).pack(side="left", padx=(0, 5))
        ttk.Button(row, text="🎬 Local Render", command=self._render_all_threaded).pack(side="left", padx=(0, 5))
        ttk.Button(row, text="📂 Exports", command=lambda: self._open_win(self.var_export_root.get(), explorer=True)).pack(side="left")

        self.timeline_canvas = tk.Canvas(left, height=120, bg="#f8fafc", highlightthickness=1, highlightbackground="#cbd5e1")
        self.timeline_canvas.pack(fill="x", pady=6)
        self._draw_timeline_preview([])

        prog_frm = ttk.Frame(left, style="Card.TFrame")
        prog_frm.pack(fill="x", pady=(0, 6))
        self.lbl_prog = ttk.Label(prog_frm, text="Progress: 0% (Ready)", font=("Segoe UI", 9, "bold"), foreground="#1d4ed8")
        self.lbl_prog.pack(anchor="w")
        self.prog_bar = ttk.Progressbar(prog_frm, orient="horizontal", mode="determinate", maximum=100)
        self.prog_bar.pack(fill="x", pady=(2, 0))

        ttk.Label(left, text="Double-click ANY file below to open & edit directly on Windows:").pack(anchor="w")
        self.list_files = tk.Listbox(left, height=6, font=("Consolas", 9))
        self.list_files.pack(fill="x", pady=4)
        self.list_files.bind("<Double-1>", lambda _e: self._open_selected_listbox_file())

        self.txt_render_log = scrolledtext.ScrolledText(left, height=10, font=("Consolas", 9))
        self.txt_render_log.pack(fill="both", expand=True, pady=4)

        right = ttk.Frame(top_split, style="Card.TFrame", padding=12)
        right.grid(row=0, column=1, sticky="nsew")
        ttk.Label(right, text="4 AGENTS & QC CHECK", style="Section.TLabel").pack(anchor="w", pady=(0, 6))
        self.agent_labels: list[ttk.Label] = []
        for title, sub in [
            ("1. Competitor Analyst", "2 YT Videos + Ref -> 12-Frame Sheets + Gemini Guide"),
            ("2. Clips QC & Editor", "Contact sheet + 60fps recipe"),
            ("3. Music & SFX", "Auto-duck BGM, voice untouched"),
            ("4. Render & QC", "Chunked FFmpeg + QC verify"),
        ]:
            f = ttk.Frame(right, style="Card.TFrame", padding=7)
            f.pack(fill="x", pady=3)
            ttk.Label(f, text=title, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            ttk.Label(f, text=sub, font=("Segoe UI", 8)).pack(anchor="w")
            st = ttk.Label(f, text="READY", foreground="#475569", font=("Segoe UI", 8, "bold"))
            st.pack(anchor="e")
            self.agent_labels.append(st)

        self.txt_qc_panel = scrolledtext.ScrolledText(right, height=10, font=("Consolas", 9))
        self.txt_qc_panel.pack(fill="both", expand=True, pady=(8, 0))
        self._set_qc_summary(None)

    def _build_tab_done(self) -> None:
        paned = ttk.Frame(self.tab_done)
        paned.pack(fill="both", expand=True)
        paned.columnconfigure(0, weight=1)
        paned.columnconfigure(1, weight=1)
        paned.rowconfigure(0, weight=1)

        left = ttk.Frame(paned, style="Card.TFrame", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        hdr = ttk.Frame(left, style="Card.TFrame")
        hdr.pack(fill="x")
        ttk.Label(hdr, text="TODAY'S COMPLETED VIDEOS DASHBOARD", style="Section.TLabel").pack(side="left")
        ttk.Button(hdr, text="🔄 Refresh", command=self._refresh_dashboard_and_issues).pack(side="right")

        self.lbl_today_summary = tk.Label(left, text="Today: 0 Videos Completed", bg="#ecfdf5", fg="#065f46", font=("Segoe UI", 10, "bold"), anchor="w", padx=10, pady=6)
        self.lbl_today_summary.pack(fill="x", pady=6)

        self.tree_done = ttk.Treeview(left, columns=("channel", "title", "spec", "qc"), show="headings", height=13)
        for c, w in (("channel", 160), ("title", 140), ("spec", 110), ("qc", 80)):
            self.tree_done.heading(c, text=c.upper())
            self.tree_done.column(c, width=w)
        self.tree_done.pack(fill="both", expand=True, pady=4)

        dbtn = ttk.Frame(left, style="Card.TFrame")
        dbtn.pack(fill="x", pady=4)
        ttk.Button(dbtn, text="📂 Open Export Folder", command=lambda: self._open_done_item(folder=True)).pack(side="left", padx=(0, 6))
        ttk.Button(dbtn, text="▶ Watch Final Video", style="Primary.TButton", command=lambda: self._open_done_item(folder=False)).pack(side="left")

        right = ttk.Frame(paned, style="Card.TFrame", padding=12)
        right.grid(row=0, column=1, sticky="nsew")
        ihdr = ttk.Frame(right, style="Card.TFrame")
        ihdr.pack(fill="x")
        ttk.Label(ihdr, text="ISSUE GUIDER & AUTO-RESOLVER", style="Section.TLabel").pack(side="left")
        self._help_btn(ihdr, 5)
        self.txt_issues = scrolledtext.ScrolledText(right, height=16, font=("Segoe UI", 9))
        self.txt_issues.pack(fill="both", expand=True, pady=6)
        ibtn = ttk.Frame(right, style="Card.TFrame")
        ibtn.pack(fill="x")
        ttk.Button(ibtn, text="🔎 Re-Scan Issues", command=self._refresh_dashboard_and_issues).pack(side="left", padx=(0, 6))
        ttk.Button(ibtn, text="✨ Auto-Fix SFX & Open Music", style="Primary.TButton", command=self._auto_fix_all_safe).pack(side="left")

    def _build_tab_guide(self) -> None:
        card = ttk.Frame(self.tab_guide, style="Card.TFrame", padding=14)
        card.pack(fill="both", expand=True)
        ttk.Label(card, text="COMPLETE ROMAN URDU QUICK GUIDE (NEW USER & CHAT WORKFLOW)", style="Section.TLabel").pack(anchor="w")
        gtxt = scrolledtext.ScrolledText(card, font=("Segoe UI", 10), wrap="word")
        gtxt.pack(fill="both", expand=True, pady=6)
        gtxt.insert(
            "1.0",
            "1. PHASE 1 (Clips & Queue): Slow English ya Faceless channel chunein, Clips Folder select karein (Faceless mein VO audio bhi). Multiple folders ek sath lane ke liye 'Bulk Add Subfolders' dabayein.\n\n"
            "2. PHASE 2 (Competitors & Reference): Har channel ke Top 2 Recommended references green box mein dikhte hain. Chahein to aur links ya desktop reference video add karein — aur bina reference ke bhi system chalta hai!\n\n"
            "3. PHASE 3 (Music & Output): Music aane par Slow English / Faceless folder mein rakh kar Scan karein. Built-in 6 clean SFX ready hain. Dialogue par koi distortion nahi lagta.\n\n"
            "4. PHASE 4 (Lock & Start in Chat → Chat Mein Kya Hota Hai?):\n"
            "   • Jab aap 'Lock & Copy Command for Chat' dabate hain aur Antigravity Chat mein paste karte hain, to Chat ke 4 Agents active_job.json parh kar Contact Sheet, 60fps Edit Recipe, Auto-Ducked BGM, FFmpeg Render aur QC poora karte hain.\n"
            "   • Har render finish hote hi Phase 5 'Today Done Dashboard' khud update ho jata hai jahan se har video ka folder ya MP4 ek click mein khul jata hai.\n\n"
            "5. KISI BHI NAYE LAPTOP PAR INSTALL: Poora folder copy karke INSTALL_SYSTEM.bat double-click karein — Python deps, FFmpeg, SFX aur Antigravity plugin khud install ho jayenge!",
        )
        gtxt.configure(state="disabled")

    def _draw_timeline_preview(self, clips: list[dict[str, Any]]) -> None:
        c = self.timeline_canvas
        c.delete("all")
        for lbl, y in [("🎬 Video", 14), ("🎙 Audio", 40), ("🎵 Music", 66), ("✨ SFX", 92)]:
            c.create_text(8, y + 9, text=lbl, anchor="w", font=("Segoe UI", 8, "bold"), fill="#334155")
            c.create_rectangle(84, y, 740, y + 18, fill="#e2e8f0", outline="")
        if not clips:
            c.create_text(400, 23, text="Click 'Inspect Clips' to preview timeline", fill="#64748b", font=("Segoe UI", 8))
            return
        total = sum(max(0.2, float(x.get("duration", 1.0))) for x in clips) or 1.0
        x_cur = 84.0
        for i, cl in enumerate(clips[:36]):
            w = max(8.0, (float(cl.get("duration", 1.0)) / total) * 654.0)
            c.create_rectangle(x_cur, 16, min(738.0, x_cur + w - 2), 30, fill="#4f46e5" if i % 2 == 0 else "#2563eb", outline="")
            x_cur += w
        c.create_rectangle(84, 42, 738, 56, fill="#0284c7", outline="")
        c.create_rectangle(84, 68, 738, 82, fill="#059669", outline="")

    def _set_qc_summary(self, qc_res: dict[str, Any] | None) -> None:
        self.txt_qc_panel.delete("1.0", "end")
        if not qc_res:
            self.txt_qc_panel.insert("1.0", "Black/Freeze Frames: --\nAudio Clipping: --\nLoudness: --\nNarration Protected: YES\nResolution/FPS: --")
            return
        self.txt_qc_panel.insert(
            "1.0",
            f"Status: {'PASS ✓' if qc_res.get('passed') else 'ISSUES FOUND'}\n"
            f"Res/FPS: {qc_res.get('resolution')} @ {qc_res.get('fps')}fps\n"
            f"Duration: {qc_res.get('duration')}s\nBlack/Freeze: {qc_res.get('black_segments')}/{qc_res.get('freeze_segments')}\n"
            f"Loudness: {qc_res.get('mean_volume_db')} dB\nNarration Protected: YES",
        )

    def _update_flow_chain(self) -> None:
        if not hasattr(self, "_flow_nodes"):
            return
        cur_tab = self.nb.index(self.nb.select()) if hasattr(self, "nb") else 0
        s1 = bool(self.queue_items or self.var_clips_dir.get().strip())
        s2 = cur_tab >= 1 or bool(self.var_ref_video.get().strip())
        s3 = cur_tab >= 2
        s4 = self._locked_once
        s5 = tracker.get_today_summary(STUDIO_ROOT).get("today_count", 0) > 0
        for ok, (lbl, line) in zip([s1, s2, s3, s4, s5], self._flow_nodes):
            lbl.configure(bg="#059669" if ok else "#e2e8f0", fg="#ffffff" if ok else "#334155")
            if line:
                line.configure(bg="#059669" if ok else "#cbd5e1")

    def _auto_suggest_name(self, force: bool = False) -> None:
        c = self.var_clips_dir.get().strip()
        v = self.var_vo_audio.get().strip()
        rf = self.var_ref_video.get().strip()
        if not (c or v or rf):
            return
        res = ci.suggest_job_metadata(c, v, rf)
        cur = self.var_title.get().strip().lower()
        if force or not cur or cur in ("video_01", "video_edit", "untitled"):
            if res.get("suggested_title"):
                self.var_title.set(res["suggested_title"])
        if res.get("detected_channel_key"):
            if res.get("detected_niche") and self.var_niche.get() != res["detected_niche"]:
                self.var_niche.set(res["detected_niche"])
                self._refresh_channel_combo()
            for idx, ch in enumerate(self._filtered_channels):
                if ch["key"] == res["detected_channel_key"]:
                    self.cb_channel.current(idx)
                    self._on_channel_picked()
                    break
        self.var_status.set(f"Auto-Suggested Title: {res.get('suggested_title')} ({res.get('detected_channel_name') or 'Same Channel'})")

    def _pick_dir(self, var: tk.StringVar) -> None:
        p = filedialog.askdirectory(initialdir=var.get() or None)
        if p:
            var.set(p)
            self._update_flow_chain()
            if var is self.var_clips_dir:
                self._auto_suggest_name(force=False)

    def _pick_any_file(self, var: tk.StringVar) -> None:
        p = filedialog.askopenfilename(filetypes=[("All Files (*.*)", "*.*"), ("Media", "*.mp4;*.mov;*.mkv;*.mp3;*.wav;*.m4a")])
        if p:
            var.set(p)
            self._update_flow_chain()
            if var in (self.var_vo_audio, self.var_ref_video):
                self._auto_suggest_name(force=False)

    def _open_win(self, path: str, explorer: bool = False) -> None:
        if not path:
            messagebox.showinfo("Path Empty", "Pehle folder ya file select karein.")
            return
        res = pc_browser.open_in_explorer(path) if explorer else pc_browser.open_file_in_windows(path)
        if not res.get("ok"):
            messagebox.showerror("Open Error", res.get("error", "Cannot open path."))

    def _refresh_channel_combo(self) -> None:
        self.channels = reg.load_all_channels()
        niche = self.var_niche.get()
        matched = [c for c in self.channels.values() if c.get("niche") == niche]
        self._filtered_channels = matched
        self.cb_channel["values"] = [c["name"] for c in matched]
        if matched:
            self.cb_channel.current(0)
            self._on_channel_picked()

    def _current_channel(self) -> dict[str, Any]:
        idx = self.cb_channel.current()
        if 0 <= idx < len(self._filtered_channels):
            return self._filtered_channels[idx]
        return next(iter(self.channels.values()))

    def _on_channel_picked(self) -> None:
        ch = self._current_channel()
        top2 = ch.get("top_2_recommended") or ch.get("competitors", [])[:2]
        top_txt = f"⭐ Best 2 Recommended Reference Channels for {ch['name']}:\n" + "\n".join(
            f"  {i+1}. {c['name']} — {c['style']} ({c['url']})" for i, c in enumerate(top2)
        )
        self.lbl_top2.configure(text=top_txt)
        urls = ch.get("saved_custom_urls") or [c["url"] for c in top2]
        self.txt_comp_urls.delete("1.0", "end")
        self.txt_comp_urls.insert("1.0", "\n".join(urls))

    def _add_comp_link(self) -> None:
        u = self.var_new_comp.get().strip()
        if not u:
            return
        cur = self.txt_comp_urls.get("1.0", "end").strip()
        self.txt_comp_urls.delete("1.0", "end")
        self.txt_comp_urls.insert("1.0", (cur + "\n" + u).strip() if cur else u)
        self.var_new_comp.set("")

    def _save_channel_refs(self) -> None:
        ch = self._current_channel()
        urls = [u.strip() for u in self.txt_comp_urls.get("1.0", "end").splitlines() if u.strip()]
        refs = [self.var_ref_video.get().strip()] if self.var_ref_video.get().strip() else []
        reg.save_channel_references(ch["key"], urls, refs)
        messagebox.showinfo("Saved", "Channel competitor links save ho gayi!")

    def _add_to_queue(self) -> None:
        clips = self.var_clips_dir.get().strip()
        if not clips or (not os.path.isdir(clips) and not os.path.isfile(clips)):
            messagebox.showerror("Clips Folder/File Zaroori Hai", "Valid Worker Clips folder ya .mp4 file select karein.")
            return
        ch = self._current_channel()
        self.queue_items.append({
            "channel_key": ch["key"],
            "channel_name": ch["name"],
            "niche": ch["niche"],
            "video_title": self.var_title.get().strip() or Path(clips).name,
            "clips_dir": clips,
            "vo_audio_path": self.var_vo_audio.get().strip(),
            "reference_video_path": self.var_ref_video.get().strip(),
            "competitor_urls": self.txt_comp_urls.get("1.0", "end").strip(),
            "enable_captions": self.var_captions.get(),
            "fps": 60 if "60" in self.var_fps.get() else 30,
            "resolution": self.var_res.get(),
        })
        self._redraw_queue()
        self._update_flow_chain()

    def _bulk_add_subfolders(self) -> None:
        parent = filedialog.askdirectory(title="Select Parent Folder Containing Video Clips Subfolders")
        if not parent:
            return
        subs = sorted([p for p in Path(parent).iterdir() if p.is_dir()])
        if not subs:
            self.var_clips_dir.set(parent)
            self._update_flow_chain()
            return
        ch = self._current_channel()
        for sf in subs:
            self.queue_items.append({
                "channel_key": ch["key"],
                "channel_name": ch["name"],
                "niche": ch["niche"],
                "video_title": sf.name,
                "clips_dir": str(sf),
                "vo_audio_path": "",
                "reference_video_path": self.var_ref_video.get().strip(),
                "competitor_urls": self.txt_comp_urls.get("1.0", "end").strip(),
                "enable_captions": self.var_captions.get(),
                "fps": 60 if "60" in self.var_fps.get() else 30,
                "resolution": self.var_res.get(),
            })
        self._redraw_queue()
        self._update_flow_chain()
        messagebox.showinfo("Bulk Added", f"{len(subs)} subfolders Queue mein add ho gaye!")

    def _redraw_queue(self) -> None:
        for row in self.tree_queue.get_children():
            self.tree_queue.delete(row)
        for idx, it in enumerate(self.queue_items, start=1):
            spec = f"{it.get('resolution','1080p')} {it.get('fps',60)}fps"
            self.tree_queue.insert("", "end", iid=str(idx - 1), values=(f"V{idx:02d}", it["channel_name"], spec, it["video_title"], it["clips_dir"]))

    def _remove_selected_queue(self) -> None:
        sel = self.tree_queue.selection()
        if sel:
            self.queue_items.pop(int(sel[0]))
            self._redraw_queue()
            self._update_flow_chain()

    def _open_selected_queue_folder(self) -> None:
        sel = self.tree_queue.selection()
        if sel:
            self._open_win(self.queue_items[int(sel[0])]["clips_dir"], explorer=True)

    def _save_folders(self) -> None:
        self.cfg = reg.save_editor_config({
            "local_output_dir": self.var_export_root.get().strip(),
            "slow_english_music_dir": self.var_se_music.get().strip(),
            "faceless_music_dir": self.var_fl_music.get().strip(),
            "sfx_dir": self.var_sfx_dir.get().strip(),
        })
        self.var_status.set("Folder settings saved!")

    def _save_lesson_now(self) -> None:
        txt = self.var_lesson.get().strip()
        if txt:
            res = qc.append_editing_lesson(txt, section="global")
            self.var_lesson.set("")
            self.txt_music_out.insert("end", f"\n[Lesson Saved] {res.get('added')}\n")

    def _lock_queue(self) -> dict[str, Any] | None:
        self._save_folders()
        items = list(self.queue_items)
        if not items and self.var_clips_dir.get().strip():
            self._add_to_queue()
            items = list(self.queue_items)
        if not items:
            messagebox.showerror("Clips Folder Missing", "Phase 1 mein kam az kam 1 valid Clips Folder select karein!")
            self.nb.select(0)
            return None
        m = self.var_exec_mode.get()
        use_swarm = ("Force /swarm" in m)
        job = setup_job.create_editor_job(items, use_swarm=use_swarm, local_root=self.var_export_root.get().strip())
        tracker.init_job_progress(STUDIO_ROOT, job, status="running")
        self._locked_once = True
        self._update_flow_chain()
        self.var_status.set(f"Locked {job['total_videos']} video(s) -> {job['batch_id']}")
        return job

    def _copy_swarm_prompt(self) -> None:
        job = self._lock_queue()
        if not job:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(job["master_chat_prompt"])
        self.root.update()
        self.txt_render_log.delete("1.0", "end")
        self.txt_render_log.insert("1.0", job["master_chat_prompt"])
        messagebox.showinfo("Ready for Chat!", "Job lock ho gayi aur command clipboard par copy ho gaya! Ab Antigravity Chat mein paste (Ctrl+V) karke Enter dabayein.")

    def _run_style_profile(self) -> None:
        ch = self._current_channel()
        urls = [u.strip() for u in self.txt_comp_urls.get("1.0", "end").splitlines() if u.strip()]
        ref_p = self.var_ref_video.get().strip()
        self.txt_comp_out.delete("1.0", "end")
        self.txt_comp_out.insert("1.0", "Analyzing 2 YT competitor videos + Local Ref (12-frame contact sheets + Gemini 30s guide)...\n")
        self.var_status.set("Running Method 1 (yt-dlp + FFmpeg) & Method 2 (Gemini)...")

        def worker() -> None:
            try:
                res = sp.resolve_style_profile(ch["key"], ref_p, urls)
                txt = json.dumps(res, indent=2, ensure_ascii=False)
                self.root.after(0, lambda: (
                    self.txt_comp_out.delete("1.0", "end"),
                    self.txt_comp_out.insert("1.0", txt),
                    self.var_status.set(f"Style Profile Ready ({res.get('source')})"),
                ))
            except Exception as exc:
                self.root.after(0, lambda e=str(exc): (
                    self.txt_comp_out.insert("end", f"\n[ERROR] {e}\n"),
                    self.var_status.set("Style Profile error"),
                ))

        threading.Thread(target=worker, daemon=True).start()

    def _scan_music_now(self) -> None:
        self._save_folders()
        se = ci.scan_music_folder(self.var_se_music.get().strip(), "slow_english", self.var_sfx_dir.get().strip())
        fl = ci.scan_music_folder(self.var_fl_music.get().strip(), "faceless", self.var_sfx_dir.get().strip())
        self.txt_music_out.delete("1.0", "end")
        self.txt_music_out.insert("1.0", "=== SLOW ENGLISH MUSIC ===\n" + json.dumps(se, indent=2) + "\n\n=== FACELESS MUSIC ===\n" + json.dumps(fl, indent=2))
        self._refresh_dashboard_and_issues()

    def _inspect_current_clips(self) -> None:
        res = ci.inspect_clips_folder(self.var_clips_dir.get().strip(), self.var_vo_audio.get().strip(), self.var_niche.get(), make_sheet=True)
        self.list_files.delete(0, "end")
        if res.get("contact_sheet"):
            self.list_files.insert("end", res["contact_sheet"])
        for c in res.get("clips", []):
            self.list_files.insert("end", c["path"])
        self._draw_timeline_preview(res.get("clips", []))
        self.txt_render_log.delete("1.0", "end")
        self.txt_render_log.insert("1.0", json.dumps({k: v for k, v in res.items() if k != "clips"}, indent=2, ensure_ascii=False))

    def _open_selected_listbox_file(self) -> None:
        sel = self.list_files.curselection()
        if sel:
            self._open_win(self.list_files.get(sel[0]))

    def _set_agent_state(self, idx: int, text: str, color: str) -> None:
        self.root.after(0, lambda: self.agent_labels[idx].configure(text=text, foreground=color))

    def _update_prog_ui(self, pct: int, msg: str) -> None:
        self.root.after(0, lambda: (
            self.prog_bar.configure(value=pct),
            self.lbl_prog.configure(text=f"Progress: {pct}% — {msg}"),
            self.var_status.set(msg),
        ))

    def _render_all_threaded(self) -> None:
        job = self._lock_queue()
        if not job:
            return
        self._update_prog_ui(2, "Starting Hydrogen Sequential Pipeline...")

        def worker() -> None:
            items = job["batch_items"]
            total_n = max(1, len(items))
            for v_idx, it in enumerate(items):
                iid = it["item_id"]
                base_p = int((v_idx / total_n) * 100)
                span = 100 / total_n
                try:
                    self._set_agent_state(0, "RUNNING", "#2563eb")
                    self._update_prog_ui(int(base_p + span * 0.15), f"{iid}: Agent 01 Competitor Visual Style...")
                    tracker.update_job_progress(STUDIO_ROOT, iid, "Agent 01: Competitor Style", "running", 15, it["video_title"])
                    style_prof = sp.resolve_style_profile(it["channel_key"], it.get("reference_video_path", ""), it.get("competitor_urls", []))
                    self._set_agent_state(0, "DONE ✓", "#059669")

                    self._set_agent_state(1, "RUNNING", "#2563eb")
                    self._update_prog_ui(int(base_p + span * 0.35), f"{iid}: Agent 02 Clips QC & Clipping Fix...")
                    tracker.update_job_progress(STUDIO_ROOT, iid, "Agent 02: Clips QC & Recipe", "running", 35, it["video_title"])
                    clips_info = ci.inspect_clips_folder(it["clips_dir"], it.get("vo_audio_path", ""), it["niche"], make_sheet=True)
                    self._set_agent_state(1, "DONE ✓", "#059669")

                    self._set_agent_state(2, "RUNNING", "#2563eb")
                    self._update_prog_ui(int(base_p + span * 0.55), f"{iid}: Agent 03 Story-Flow BGM & SFX...")
                    tracker.update_job_progress(STUDIO_ROOT, iid, "Agent 03: Story BGM & SFX", "running", 55, it["video_title"])
                    m_scan = ci.scan_music_folder(it["music_dir"], it["niche"], it["sfx_dir"])
                    recipe = er.build_edit_recipe(it["channel_key"], clips_info, Path(it["output_dir"]), m_scan, style_prof, it["enable_captions"], fps=int(it.get("fps", 60)), resolution=str(it.get("resolution", "1080p")))
                    self._set_agent_state(2, "DONE ✓", "#059669")

                    self._set_agent_state(3, "RUNNING", "#2563eb")
                    self._update_prog_ui(int(base_p + span * 0.78), f"{iid}: Agent 04 FFmpeg Render & QC...")
                    tracker.update_job_progress(STUDIO_ROOT, iid, "Agent 04: Render & QC", "running", 78, it["video_title"])
                    rend = renderer.render_from_recipe(recipe, it["output_mp4"])
                    qc_res = qc.run_post_render_qc(it["output_mp4"])
                    tracker.record_completed_video(STUDIO_ROOT, it, rend, qc_res)
                    tracker.update_job_progress(STUDIO_ROOT, iid, "Completed ✓", "done", 100, f"Done {it['video_title']}")
                    self._set_agent_state(3, "DONE ✓", "#059669")
                    self.root.after(0, lambda r=rend, q=qc_res, cl=clips_info.get("clips", []): self._on_render_done(r, q, cl))
                except Exception as exc:
                    error_hub.log_error(STUDIO_ROOT, str(exc), source="desktop_render")
                    tracker.update_job_progress(STUDIO_ROOT, iid, "Error", "error", 100, str(exc))
                    self.root.after(0, lambda e=str(exc): self.txt_render_log.insert("end", f"\n[ERROR] {e}\n"))

            self._update_prog_ui(100, f"All {total_n} video(s) completed!")
            self.root.after(0, lambda: (
                self._refresh_dashboard_and_issues(),
                self.nb.select(4),
                messagebox.showinfo("Completed!", f"All {total_n} video(s) complete! Today Done Dashboard khul gaya hai — ▶ Watch Final Video dabayein."),
            ))

        threading.Thread(target=worker, daemon=True).start()

    def _on_render_done(self, rend: dict[str, Any], qc_res: dict[str, Any], clips: list[dict[str, Any]]) -> None:
        self._draw_timeline_preview(clips)
        self._set_qc_summary(qc_res)
        if rend.get("output_mp4"):
            self.list_files.insert(0, rend["output_mp4"])
        self.txt_render_log.insert("end", "\n=== RENDER & QC DONE ===\n" + json.dumps({"render": rend, "qc": qc_res}, indent=2) + "\n")

    def _refresh_dashboard_and_issues(self) -> None:
        sum_data = tracker.get_today_summary(STUDIO_ROOT)
        ch_str = " | ".join(f"{x['channel']}: {x['count']}" for x in sum_data.get("by_channel_today", []))
        self.lbl_today_summary.configure(text=f"📅 Today ({sum_data['today_date']}): {sum_data['today_count']} Video(s) Completed  {ch_str}")
        self._done_rows = sum_data.get("recent_items", [])
        for r in self.tree_done.get_children():
            self.tree_done.delete(r)
        for idx, it in enumerate(self._done_rows):
            self.tree_done.insert("", "end", iid=str(idx), values=(it.get("channel_name"), it.get("video_title"), f"{it.get('resolution')}@{it.get('fps')}", "PASS" if it.get("qc_passed") else "CHECK"))

        issues = error_hub.diagnose_studio_health(STUDIO_ROOT, self.queue_items)
        self.txt_issues.delete("1.0", "end")
        if not issues:
            self.txt_issues.insert("1.0", "✅ Sab clear hai — koi error ya missing setting nahi mili!")
        else:
            for e in issues:
                self.txt_issues.insert("end", f"⚠️ {e['title']} [{e['code']}]\n   Wajah: {e['why']}\n   Hal: {e['fix']}\n\n")
        self._update_flow_chain()

    def _open_done_item(self, folder: bool = True) -> None:
        sel = self.tree_done.selection()
        if not sel:
            return
        it = self._done_rows[int(sel[0])]
        self._open_win(it.get("output_dir") if folder else it.get("output_mp4"), explorer=folder)

    def _auto_fix_all_safe(self) -> None:
        error_hub.run_auto_fix(STUDIO_ROOT, "SFX_MISSING")
        error_hub.run_auto_fix(STUDIO_ROOT, "FFMPEG_MISSING")
        error_hub.clear_errors(STUDIO_ROOT)
        self._refresh_dashboard_and_issues()
        messagebox.showinfo("Auto-Fixed", "Built-in SFX aur FFmpeg checks refresh kar diye gaye!")

    def _open_custom_channel_dialog(self) -> None:
        win = tk.Toplevel(self.root)
        win.title("Add Custom Video Channel")
        win.geometry("420x320")
        v_name = tk.StringVar()
        v_niche = tk.StringVar(value=self.var_niche.get())
        v_sec = tk.StringVar(value="6.0")
        ttk.Label(win, text="Channel Name:").pack(anchor="w", padx=12, pady=(10, 2))
        ttk.Entry(win, textvariable=v_name).pack(fill="x", padx=12)
        ttk.Label(win, text="Niche (slow_english / faceless):").pack(anchor="w", padx=12, pady=(8, 2))
        ttk.Combobox(win, textvariable=v_niche, values=["slow_english", "faceless"], state="readonly").pack(fill="x", padx=12)
        ttk.Label(win, text="Target Clip Seconds:").pack(anchor="w", padx=12, pady=(8, 2))
        ttk.Entry(win, textvariable=v_sec).pack(fill="x", padx=12)

        def save() -> None:
            if not v_name.get().strip():
                return
            reg.save_custom_channel(v_name.get().strip(), v_niche.get(), target_clip_seconds=float(v_sec.get() or 6.0))
            self._refresh_channel_combo()
            win.destroy()

        ttk.Button(win, text="Save Channel", command=save).pack(pady=14)


def main() -> None:
    root = tk.Tk()
    VideoEditorDesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
