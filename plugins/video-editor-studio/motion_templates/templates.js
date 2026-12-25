/* Video Editor Studio v2.0 — 10 Faceless Templates + Slow English Vocab Popup
 * Deterministic frame-accurate easing:
 *   Entrance: cubic-bezier(0.16, 1, 0.3, 1)  (snappy deceleration)
 *   Exit:     cubic-bezier(0.7, 0, 0.84, 0)  (clean acceleration)
 *   Ambient:  subtle 1.00 -> 1.03 scale / 4px float while held
 */
(function () {
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function lerp(a, b, t) { return a + (b - a) * t; }

  // Exact cubic-bezier solver (Newton-Raphson)
  function cubicBezier(p1x, p1y, p2x, p2y) {
    function sampleX(t) { return ((1 - 3 * p2x + 3 * p1x) * t + (3 * p2x - 6 * p1x)) * t * t + 3 * p1x * t; }
    function sampleY(t) { return ((1 - 3 * p2y + 3 * p1y) * t + (3 * p2y - 6 * p1y)) * t * t + 3 * p1y * t; }
    function derivX(t) { return (3 * (1 - 3 * p2x + 3 * p1x) * t + 2 * (3 * p2x - 6 * p1x)) * t + 3 * p1x; }
    return function (x) {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      let t = x;
      for (let i = 0; i < 6; i++) {
        const dx = sampleX(t) - x;
        const d = derivX(t);
        if (Math.abs(dx) < 1e-5 || Math.abs(d) < 1e-5) break;
        t = clamp(t - dx / d, 0, 1);
      }
      return sampleY(t);
    };
  }

  const easeOut = cubicBezier(0.16, 1, 0.3, 1);
  const easeIn = cubicBezier(0.7, 0, 0.84, 0);

  function env(t, dur, inSec = 0.45, outSec = 0.30) {
    const enter = easeOut(clamp(t / Math.max(0.05, inSec), 0, 1));
    const exitStart = Math.max(inSec, dur - outSec);
    const exit = t >= exitStart ? easeIn(clamp((t - exitStart) / Math.max(0.05, outSec), 0, 1)) : 0;
    const vis = enter * (1 - exit);
    const holdProg = clamp(t / Math.max(0.1, dur), 0, 1);
    const ambientScale = lerp(1.0, 1.028, holdProg);
    const ambientY = Math.sin(holdProg * Math.PI) * -4.0;
    return { enter, exit, vis, holdProg, ambientScale, ambientY };
  }

  function esc(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtNum(n, dec = 0) {
    return Number(n).toLocaleString("en-US", {
      minimumFractionDigits: dec,
      maximumFractionDigits: dec,
    });
  }

  function brackets(theme) {
    if (theme === "beyondblue" || theme === "forgotten_fleet") {
      return '<span class="bracket b-tl"></span><span class="bracket b-tr"></span><span class="bracket b-bl"></span><span class="bracket b-br"></span>';
    }
    return "";
  }

  const RENDERERS = {
    chapter_title(root, data, theme) {
      const title = esc(data.title || "CHAPTER ONE");
      const sub = esc(data.subtitle || "");
      const eyebrow = esc(data.eyebrow || (theme === "borninlore" ? "ARCHIVE RECORD" : theme === "forgotten_fleet" ? "NAVAL FILE" : theme === "beyondblue" ? "DEPTH LOG" : ""));
      root.innerHTML = `
        <div class="tpl-chapter">
          <div class="backdrop" id="mgBox">
            ${eyebrow ? `<div class="eyebrow" id="mgEye">${eyebrow}</div>` : ""}
            <div class="title" id="mgTitle">${title}</div>
            <div class="hairline" id="mgLine"></div>
            ${sub ? `<div class="subtitle" id="mgSub">${sub}</div>` : ""}
          </div>
        </div>`;
      return (t, dur) => {
        const e = env(t, dur, 0.50, 0.32);
        const blur = (1 - e.enter) * 8;
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateY(${((1 - e.enter) * 18 + e.ambientY - e.exit * 14).toFixed(2)}px) scale(${e.ambientScale.toFixed(4)})`;
        const ttl = root.querySelector("#mgTitle");
        ttl.style.filter = blur > 0.1 ? `blur(${blur.toFixed(2)}px)` : "none";
        const lineP = easeOut(clamp((t - 0.12) / 0.45, 0, 1)) * (1 - e.exit);
        root.querySelector("#mgLine").style.transform = `scaleX(${lineP.toFixed(4)})`;
        const subEl = root.querySelector("#mgSub");
        if (subEl) subEl.style.opacity = (easeOut(clamp((t - 0.22) / 0.40, 0, 1)) * (1 - e.exit)).toFixed(4);
      };
    },

    location_date_stamp(root, data, theme) {
      const loc = esc(data.location || "");
      const date = esc(data.date || "");
      const coords = esc(data.coords || "");
      const fullMeta = [date, coords].filter(Boolean).join("  //  ");
      root.innerHTML = `
        <div class="tpl-stamp mg-card" id="mgBox">
          ${brackets(theme)}
          <div class="loc" id="mgLoc">${loc}</div>
          <div class="meta tabular" id="mgMeta">${fullMeta}</div>
        </div>`;
      const metaRaw = [data.date || "", data.coords || ""].filter(Boolean).join("  //  ");
      const metaEl = root.querySelector("#mgMeta");
      return (t, dur) => {
        const e = env(t, dur, 0.38, 0.28);
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateX(${((1 - e.enter) * -42 - e.exit * 28).toFixed(2)}px) translateY(${e.ambientY.toFixed(2)}px)`;
        const typed = Math.floor(clamp((t - 0.10) / 0.75, 0, 1) * metaRaw.length);
        metaEl.textContent = metaRaw.slice(0, typed);
      };
    },

    stat_counter(root, data, theme) {
      const label = esc(data.label || "METRIC");
      const prefix = data.prefix || "";
      const suffix = data.suffix || "";
      const sv = Number(data.start_val ?? 0);
      const ev = Number(data.end_val ?? 100);
      const dec = Number.isInteger(ev) && Number.isInteger(sv) ? 0 : 1;
      root.innerHTML = `
        <div class="tpl-stat mg-card" id="mgBox">
          ${brackets(theme)}
          <div class="label">${label}</div>
          <div class="num tabular" id="mgNum">${esc(prefix + fmtNum(sv, dec) + suffix)}</div>
        </div>`;
      const numEl = root.querySelector("#mgNum");
      return (t, dur) => {
        const e = env(t, dur, 0.40, 0.28);
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateY(${((1 - e.enter) * 32 + e.ambientY + e.exit * 18).toFixed(2)}px) scale(${e.ambientScale.toFixed(4)})`;
        const cp = easeOut(clamp((t - 0.08) / Math.min(1.6, dur * 0.55), 0, 1));
        numEl.textContent = prefix + fmtNum(lerp(sv, ev, cp), dec) + suffix;
      };
    },

    ocean_depth_meter(root, data, theme) {
      const sD = Number(data.start_depth_m ?? 0);
      const eD = Number(data.end_depth_m ?? 3800);
      const maxScale = Math.max(4000, Math.ceil(Math.max(sD, eD) / 1000) * 1000, 11000);
      const zone = esc(data.zone_name || "MIDNIGHT ZONE");
      const press = Number(data.pressure_atm ?? Math.max(1, Math.round(eD / 10)));
      const ticks = [0, Math.round(maxScale * 0.25), Math.round(maxScale * 0.5), Math.round(maxScale * 0.75), maxScale];
      root.innerHTML = `
        <div class="tpl-depth mg-card" id="mgBox">
          ${brackets(theme)}
          <div class="zone-badge" id="mgZone">${zone}</div>
          <div class="ruler-wrap">
            <div class="bar-bg"><div class="bar-fill" id="mgFill"></div></div>
            <div class="ticks tabular">${ticks.map((tk) => `<span>${fmtNum(tk)}m</span>`).join("")}</div>
          </div>
          <div>
            <div class="readout-num tabular" id="mgDepth">${fmtNum(sD)}m</div>
            <div class="readout-sub tabular" id="mgPress">${fmtNum(Math.round(press * 0.1))} ATM</div>
          </div>
        </div>`;
      const fillEl = root.querySelector("#mgFill");
      const depthEl = root.querySelector("#mgDepth");
      const pressEl = root.querySelector("#mgPress");
      const zoneEl = root.querySelector("#mgZone");
      return (t, dur) => {
        const e = env(t, dur, 0.45, 0.35);
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateX(${((1 - e.enter) * 52 + e.exit * 40).toFixed(2)}px)`;
        const p = easeOut(clamp(t / Math.max(0.8, dur * 0.78), 0, 1));
        const curD = lerp(sD, eD, p);
        const pct = clamp((curD / maxScale) * 100, 2, 100);
        const danger = curD >= 4000;
        const col = danger ? "#ff3b30" : "#00e5ff";
        fillEl.style.height = `${pct.toFixed(2)}%`;
        fillEl.style.background = col;
        zoneEl.style.borderColor = col;
        zoneEl.style.color = col;
        pressEl.style.color = col;
        depthEl.textContent = `${fmtNum(Math.round(curD))}m`;
        pressEl.textContent = `${fmtNum(Math.round(lerp(Math.max(1, sD / 10), press, p)))} ATM`;
      };
    },

    sonar_ping_callout(root, data, theme) {
      const xPct = clamp(Number(data.x_pct ?? 55), 14, 82);
      const yPct = clamp(Number(data.y_pct ?? 46), 16, 74);
      const lbl = esc(data.label || "SIGNAL DETECTED");
      const sub = esc(data.sublabel || "");
      const color = data.color || (theme === "forgotten_fleet" ? "#f4a261" : "#00e5ff");
      const toRight = xPct < 60;
      const boxStyle = toRight ? "left: 72px; top: -68px;" : "right: 72px; top: -68px;";
      const linePath = toRight ? "M 0 0 L 42 -42 L 72 -42" : "M 0 0 L -42 -42 L -72 -42";
      root.innerHTML = `
        <div class="tpl-sonar" style="--accent:${esc(color)};">
          <div class="sonar-anchor" id="mgAnchor" style="left:${xPct}%; top:${yPct}%;">
            <div class="sonar-ring" id="mgR1"></div>
            <div class="sonar-ring" id="mgR2"></div>
            <div class="sonar-dot"></div>
            <svg width="240" height="160" viewBox="-120 -80 240 160" style="position:absolute; left:-120px; top:-80px; overflow:visible;">
              <path d="${linePath}" stroke="${esc(color)}" stroke-width="3" fill="none" stroke-dasharray="140" id="mgLine"/>
            </svg>
            <div class="sonar-label-box mg-card" id="mgLbl" style="${boxStyle}">
              <div class="lbl">${lbl}</div>
              ${sub ? `<div class="sub tabular">${sub}</div>` : ""}
            </div>
          </div>
        </div>`;
      const r1 = root.querySelector("#mgR1");
      const r2 = root.querySelector("#mgR2");
      const line = root.querySelector("#mgLine");
      const lblBox = root.querySelector("#mgLbl");
      return (t, dur) => {
        const e = env(t, dur, 0.30, 0.25);
        root.querySelector("#mgAnchor").style.opacity = (1 - e.exit).toFixed(4);
        const cyc1 = (t % 1.4) / 1.4;
        const cyc2 = ((t + 0.7) % 1.4) / 1.4;
        r1.style.transform = `scale(${lerp(0.2, 2.0, cyc1).toFixed(3)})`;
        r1.style.opacity = ((1 - cyc1) * 0.9 * e.vis).toFixed(3);
        r2.style.transform = `scale(${lerp(0.2, 2.0, cyc2).toFixed(3)})`;
        r2.style.opacity = ((1 - cyc2) * 0.9 * e.vis).toFixed(3);
        const lp = easeOut(clamp((t - 0.12) / 0.38, 0, 1));
        line.style.strokeDashoffset = (140 * (1 - lp)).toFixed(2);
        lblBox.style.opacity = (easeOut(clamp((t - 0.25) / 0.35, 0, 1)) * (1 - e.exit)).toFixed(4);
        lblBox.style.transform = `translateY(${((1 - lp) * 12).toFixed(2)}px)`;
      };
    },

    doc_highlighter(root, data, theme) {
      const src = esc(data.source_title || "ARCHIVE DOCUMENT");
      const quote = String(data.quote_text || "");
      const phrase = String(data.highlight_phrase || "");
      let qHtml = esc(quote);
      if (phrase && quote.toLowerCase().includes(phrase.toLowerCase())) {
        const idx = quote.toLowerCase().indexOf(phrase.toLowerCase());
        const before = esc(quote.slice(0, idx));
        const match = esc(quote.slice(idx, idx + phrase.length));
        const after = esc(quote.slice(idx + phrase.length));
        qHtml = `${before}<span class="hl-wrap"><span class="hl-bar" id="mgHl"></span>${match}</span>${after}`;
      }
      const isPaper = theme === "the_opening";
      root.innerHTML = `
        <div class="tpl-doc mg-card ${isPaper ? "paper" : ""}" id="mgBox">
          <div class="source">${src}</div>
          <div class="quote">"${qHtml}"</div>
        </div>`;
      const hl = root.querySelector("#mgHl");
      return (t, dur) => {
        const e = env(t, dur, 0.45, 0.30);
        const tilt = isPaper ? -1.4 : 0;
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateX(${((1 - e.enter) * 44 - e.exit * 24).toFixed(2)}px) rotate(${tilt}deg) translateY(${e.ambientY.toFixed(2)}px)`;
        if (hl) {
          const hp = easeOut(clamp((t - 0.45) / 0.85, 0, 1));
          hl.style.transform = `scaleX(${hp.toFixed(4)})`;
        }
      };
    },

    entity_spec_card(root, data, theme) {
      const badge = esc(data.badge || "FILE");
      const header = esc(data.header || "ENTITY");
      const rows = (Array.isArray(data.rows) ? data.rows : []).slice(0, 4);
      root.innerHTML = `
        <div class="tpl-spec mg-card" id="mgBox">
          ${brackets(theme)}
          <div class="badge">${badge}</div>
          <div class="hdr">${header}</div>
          ${rows.map((r, i) => `
            <div class="spec-row" id="mgR${i}">
              <span class="spec-k">${esc(r.k || "")}</span>
              <span class="spec-v tabular">${esc(r.v || "")}</span>
            </div>`).join("")}
        </div>`;
      return (t, dur) => {
        const e = env(t, dur, 0.42, 0.30);
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateX(${((1 - e.enter) * -48 - e.exit * 30).toFixed(2)}px) translateY(${e.ambientY.toFixed(2)}px)`;
        rows.forEach((_, i) => {
          const rp = easeOut(clamp((t - (0.18 + i * 0.12)) / 0.32, 0, 1));
          const el = root.querySelector(`#mgR${i}`);
          el.style.opacity = (rp * (1 - e.exit)).toFixed(4);
          el.style.transform = `translateX(${((1 - rp) * 18).toFixed(2)}px)`;
        });
      };
    },

    timeline_progress(root, data, theme) {
      const nodes = (Array.isArray(data.nodes) ? data.nodes : []).slice(0, 5);
      const actIdx = clamp(Number(data.active_index ?? 0), 0, Math.max(0, nodes.length - 1));
      const fillTarget = nodes.length <= 1 ? 100 : (actIdx / (nodes.length - 1)) * 100;
      root.innerHTML = `
        <div class="tpl-timeline mg-card" id="mgBox">
          ${brackets(theme)}
          <div class="tl-track"><div class="tl-fill" id="mgFill"></div></div>
          <div class="tl-nodes">
            ${nodes.map((nd, i) => `
              <div class="tl-node ${i === actIdx ? "active" : ""}">
                <div class="tl-year tabular">${esc(nd.year || "")}</div>
                <div class="tl-dot"></div>
                <div class="tl-lbl">${esc(nd.label || "")}</div>
              </div>`).join("")}
          </div>
        </div>`;
      const fill = root.querySelector("#mgFill");
      return (t, dur) => {
        const e = env(t, dur, 0.42, 0.30);
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateY(${((1 - e.enter) * -28 - e.exit * 18).toFixed(2)}px)`;
        const fp = easeOut(clamp((t - 0.18) / 0.70, 0, 1));
        fill.style.width = `${(fillTarget * fp).toFixed(2)}%`;
      };
    },

    kinetic_hook_text(root, data) {
      const lines = (Array.isArray(data.lines) ? data.lines : [String(data.text || "")]).slice(0, 3);
      const accentWord = String(data.accent_word || "").toLowerCase();
      let wordIdx = 0;
      const htmlLines = lines.map((ln) => {
        const words = String(ln).split(/\s+/).filter(Boolean);
        return `<div class="kin-line">${words.map((w) => {
          const clean = w.toLowerCase().replace(/[^a-z0-9]/g, "");
          const isAcc = accentWord && clean === accentWord.replace(/[^a-z0-9]/g, "");
          const id = `mgW${wordIdx++}`;
          return `<span class="kin-word ${isAcc ? "accent" : ""}" id="${id}">${esc(w)}</span>`;
        }).join("")}</div>`;
      }).join("");
      root.innerHTML = `<div class="tpl-kinetic" id="mgBox">${htmlLines}</div>`;
      const totalWords = wordIdx;
      return (t, dur) => {
        const e = env(t, dur, 0.30, 0.28);
        root.querySelector("#mgBox").style.opacity = (1 - e.exit).toFixed(4);
        root.querySelector("#mgBox").style.transform = `scale(${e.ambientScale.toFixed(4)})`;
        for (let i = 0; i < totalWords; i++) {
          const wp = easeOut(clamp((t - i * 0.08) / 0.42, 0, 1));
          const el = root.querySelector(`#mgW${i}`);
          el.style.transform = `translateY(${((1 - wp) * 115).toFixed(2)}%)`;
        }
      };
    },

    dual_bar_compare(root, data, theme) {
      const title = esc(data.title || "COMPARISON");
      const a = data.item_a || { label: "A", val: 50 };
      const b = data.item_b || { label: "B", val: 100 };
      const unit = esc(data.unit || "");
      const maxV = Math.max(1, Number(a.val || 0), Number(b.val || 0));
      const pA = clamp((Number(a.val || 0) / maxV) * 100, 4, 100);
      const pB = clamp((Number(b.val || 0) / maxV) * 100, 4, 100);
      root.innerHTML = `
        <div class="tpl-compare mg-card" id="mgBox">
          ${brackets(theme)}
          <div class="cmp-title">${title}</div>
          <div class="cmp-item">
            <div class="cmp-meta"><span>${esc(a.label || "")}</span><span class="tabular" id="mgVA">0 ${unit}</span></div>
            <div class="cmp-track"><div class="cmp-fill alt" id="mgBA"></div></div>
          </div>
          <div class="cmp-item">
            <div class="cmp-meta"><span>${esc(b.label || "")}</span><span class="tabular" id="mgVB">0 ${unit}</span></div>
            <div class="cmp-track"><div class="cmp-fill" id="mgBB"></div></div>
          </div>
        </div>`;
      const ba = root.querySelector("#mgBA"), bb = root.querySelector("#mgBB");
      const va = root.querySelector("#mgVA"), vb = root.querySelector("#mgVB");
      return (t, dur) => {
        const e = env(t, dur, 0.42, 0.30);
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateY(${((1 - e.enter) * 34 + e.ambientY + e.exit * 18).toFixed(2)}px)`;
        const bp = easeOut(clamp((t - 0.16) / 1.0, 0, 1));
        ba.style.width = `${(pA * bp).toFixed(2)}%`;
        bb.style.width = `${(pB * bp).toFixed(2)}%`;
        va.textContent = `${fmtNum(Math.round(Number(a.val || 0) * bp))} ${unit}`.trim();
        vb.textContent = `${fmtNum(Math.round(Number(b.val || 0) * bp))} ${unit}`.trim();
      };
    },

    vocab_popup_card(root, data) {
      const word = esc(data.word || "WORD");
      const meaning = esc(data.meaning || "");
      root.innerHTML = `
        <div class="tpl-vocab" id="mgBox">
          <div class="tag">NEW WORD</div>
          <div class="word">${word}</div>
          <div class="meaning">${meaning}</div>
        </div>`;
      return (t, dur) => {
        const e = env(t, dur, 0.35, 0.28);
        const box = root.querySelector("#mgBox");
        box.style.opacity = e.vis.toFixed(4);
        box.style.transform = `translateX(${((1 - e.enter) * 36 + e.exit * 28).toFixed(2)}px) translateY(${e.ambientY.toFixed(2)}px)`;
      };
    },
  };

  let activeUpdater = null;
  let activeDur = 3.5;

  window.__loadOverlay = function (spec) {
    const stage = document.getElementById("stage");
    const theme = spec.theme || "borninlore";
    const tpl = spec.template || "chapter_title";
    activeDur = Math.max(0.5, Number(spec.duration_sec || 3.5));
    stage.className = `theme-${theme}`;
    const fn = RENDERERS[tpl] || RENDERERS.chapter_title;
    activeUpdater = fn(stage, spec.data || {}, theme);
    window.__setTime(0);
    return { ok: true, template: tpl, theme, duration_sec: activeDur };
  };

  window.__setTime = function (sec) {
    if (activeUpdater) activeUpdater(clamp(Number(sec || 0), 0, activeDur), activeDur);
  };
})();
