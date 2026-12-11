"""Git-specific scene elements for the "Plumbing" look. Imported by dsl.py, which attaches them to Scene.

Every value shown should come from a demo repo (demo/*.py -> demo/out/*.json), written as {{key}} in the spec;
tools/build.py fills the keys from the episode's "facts" file and stops on an unknown key.

hash:   {"x","y","text": "{{c1}}","size": 40,"short": 7,"tone": "commit","label": "COMMIT","at", "decode": true, "dur": 0.9}
        a 40-char id; the first `short` chars bold in the tone; resolves out of hex noise (hacker-flip-3d decode)
object: {"x","y","w","kind": "blob|tree|commit|tag","hash": "{{t1}}","title": "README.md","lines": ["..."],"size": 24,
         "at","lines_at": cue, "short": false}
        a typed object card: coloured type tab, decoded hash, body lines that slide in (card-morph look, rides in on a rail)
term:   {"x","y","w","title": "~/hello","size": 26,"lines": [{"cmd": "git cat-file -t {{c1}}","at": cue},{"print": "commit","at": cue}],
         "at"}  light terminal; commands type in with a caret, output lines drop in under them
files:  {"x","y","w","size": 28,"rows": [{"name": ".git/","depth": 0,"kind": "dir|file|blob|tree|commit","note": "{{c1_short}}",
         "tone","at","hl": cue}], "at"}  a file tree that grows one row per mention
dag:    {"x","y","nodes": [{"id": "c1","x": 0,"y": 0,"label": "{{c1_short}}","sub": "First commit","tone": "commit","at"}],
         "refs": [{"name": "main","node": "c1","at","moves": [{"node": "c2","at"}],"tone": "ref","side": "up"}], "r": 34}
        commits as dots; parent links draw themselves child -> parent (svg-path-draw); ref pills glide between commits
marker: {"x","y","w","h","style": "circle|underline|box","tone": "commit","at","out"}  a hand-drawn mark (css-marker-patterns)
"""
import html as _html
import json
import math

DECODE_JS = """
function decodeText(sel, finalText, t, dur) {
  const el = document.querySelector(sel); const G = "0123456789abcdef"; const n = finalText.length; const p = { v: 0 };
  tl.fromTo(p, { v: 0 }, { v: 1, duration: dur, ease: "none", onUpdate: () => {
    let s = "";
    for (let i = 0; i < n; i++) {
      const f = 0.25 + 0.75 * i / Math.max(1, n - 1); const ch = finalText[i];
      s += (p.v >= f || ch === " ") ? ch : G[(i * 7 + Math.floor(p.v * 48) + ch.charCodeAt(0)) %% 16];
    }
    el.textContent = s; } }, t);
}
"""


def attach(Scene, TONE, FILL, INK, MUTED, LINE, PANEL, CODEBG, CODEHEAD, highlight):
    esc = _html.escape

    def hash_spans(self, i, text, short, tone, size, weight=500):
        a, b = text[:short], text[short:]
        return (f'<span id="{i}-a" style="font-weight:700;color:{TONE[tone]}">{esc(a)}</span>'
                f'<span id="{i}-b" style="color:{MUTED};font-weight:{weight}">{esc(b)}</span>')

    def decode(self, i, text, short, t, dur):
        self.js.append(f'decodeText("#{i}-a", {text[:short]!r}, {t}, {dur * 0.6:.2f});')
        if text[short:]:
            self.js.append(f'decodeText("#{i}-b", {text[short:]!r}, {t}, {dur:.2f});')

    def el_hash(self, e):
        i = self.nid()
        size, tone, short = e.get("size", 40), e.get("tone", "commit"), e.get("short", 7)
        text = e["text"]
        lab = (f'<div class="lbl" style="position:relative;margin-bottom:12px;color:{TONE[tone]}">{esc(e["label"])}</div>'
               if e.get("label") else "")
        self.html.append(f'<div id="{i}" class="abs d" style="left:{e["x"]}px;top:{e["y"]}px;width:{e.get("w", 1600)}px;text-align:{e.get("align", "left")}">{lab}'
                         f'<div style="font:500 {size}px/1.2 var(--mono);letter-spacing:0.02em;white-space:nowrap">'
                         f'{hash_spans(self, i, text, short, tone, size)}</div></div>')
        self.reveal("#" + i, e, motion=e.get("motion", "rise"))
        if e.get("decode", True):
            decode(self, i, text, short, self.when(e.get("at"), e.get("delay", 0.0)), e.get("dur", 0.9))

    def el_object(self, e):
        i = self.nid()
        kind = e.get("kind", "blob")
        x, y, w = e["x"], e["y"], e.get("w", 560)
        size = e.get("size", 24)
        lh = round(size * 1.45)
        lines = e.get("lines", [])
        hs = e.get("hash_size", 22)
        head = 58
        hrow = (hs + 26) if e.get("hash") else 0
        h = e.get("h", head + hrow + 18 + lh * len(lines) + (18 if lines else 0))
        parts = [f'<div id="{i}" class="obj d" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-color:{TONE[kind]}">',
                 f'<div class="abs" style="left:0;top:0;width:{w}px;height:{head}px;background:{FILL[kind]};border-bottom:2px solid {TONE[kind]}"></div>',
                 f'<div class="abs objtype" style="left:20px;top:13px;background:{TONE[kind]}">{esc(kind.upper())}</div>',
                 f'<div class="abs" style="left:{40 + len(kind) * 15 + 30}px;top:0;height:{head}px;display:flex;align-items:center;'
                 f'font:600 {e.get("title_size", 26)}px/1 var(--mono);color:{INK};white-space:nowrap">{esc(e.get("title", ""))}</div>']
        if e.get("hash"):
            short = e.get("short", 7)
            hid = f"{i}-h"
            parts.append(f'<div class="abs" style="left:22px;top:{head + 14}px;font:500 {hs}px/1.2 var(--mono);white-space:nowrap">'
                         f'{hash_spans(self, hid, e["hash"], short, kind, hs)}</div>')
        for n, line in enumerate(lines):
            parts.append(f'<div id="{i}-l{n}" class="abs" style="left:22px;top:{head + hrow + 14 + n * lh}px;width:{w - 44}px;white-space:pre;overflow:hidden;'
                         f'font:400 {size}px/{lh}px var(--mono);color:{INK}">{highlight(line, e.get("lang", "text"))}</div>')
        parts.append("</div>")
        self.html.append("".join(parts))
        self.reveal("#" + i, e, motion=e.get("motion", "rail"))
        t = self.when(e.get("at"), e.get("delay", 0.0))
        if e.get("hash") and e.get("decode", True):
            decode(self, f"{i}-h", e["hash"], e.get("short", 7), f"({t}) + 0.2", e.get("dur", 0.8))
        if lines:
            lt = self.when(e["lines_at"]) if e.get("lines_at") else f"({t}) + 0.35"
            self.js.append(f'tl.fromTo("#{i} [id^={i}-l]", {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power3.out", stagger: 0.07 }}, {lt});')

    def el_term(self, e):
        i = self.nid()
        x, y, w = e["x"], e["y"], e.get("w", 1000)
        size = e.get("size", 26)
        lh = round(size * 1.5)
        head = 50
        rows = []
        for ln in e["lines"]:
            if "cmd" in ln:
                rows.append(("cmd", ln["cmd"], ln))
            else:
                for k, o in enumerate(str(ln["print"]).split("\n")):
                    rows.append(("out", o, dict(ln, delay=ln.get("delay", 0.0) + 0.04 * k)))
        h = e.get("h", head + 22 + lh * len(rows) + 22)
        skin = e.get("skin", "light")
        SK = {"light": None,
              "crt": {"bg": "#07110a", "head": "#0d1d12", "line": "#1d3a27", "cmd": "#9dffb4", "out": "#5fd47e", "prompt": "#7cff9b", "title": "#4c8f5f", "glow": "0 0 6px rgba(124,255,155,.55)"},
              "amber": {"bg": "#140d03", "head": "#21160a", "line": "#4a3414", "cmd": "#ffc46b", "out": "#e09a3c", "prompt": "#ffb347", "title": "#a8783a", "glow": "0 0 6px rgba(255,179,71,.5)"}}[skin]
        bgcss = f"background:{SK['bg']};border-color:{SK['line']};" if SK else ""
        parts = [f'<div id="{i}" class="panel d term" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;overflow:hidden;{bgcss}">',
                 f'<div class="abs" style="left:0;top:0;width:{w}px;height:{head}px;background:{SK["head"] if SK else CODEHEAD};border-bottom:2px solid {SK["line"] if SK else LINE}"></div>',
                 ''.join(f'<div class="abs" style="left:{20 + 20 * k}px;top:19px;width:12px;height:12px;border-radius:50%;background:{c}"></div>'
                         for k, c in enumerate(("#d9826f", "#d8b25c", "#8fb487"))),
                 f'<div class="abs" style="left:96px;top:0;height:{head}px;display:flex;align-items:center;font:500 20px/1 var(--mono);color:{SK["title"] if SK else MUTED}">'
                 f'{esc(e.get("title", "~/hello"))}</div>']
        if SK:  # phosphor screen: scanlines and a faint vignette
            parts.append(f'<div class="abs" data-layout-ignore style="left:0;top:{head}px;width:{w}px;height:{h - head}px;pointer-events:none;'
                         f'background:repeating-linear-gradient(180deg,rgba(0,0,0,.28) 0 2px,transparent 2px 4px),'
                         f'radial-gradient(120% 90% at 50% 50%,transparent 60%,rgba(0,0,0,.45) 100%);z-index:2"></div>')
        js = []
        for n, (kind, text, ln) in enumerate(rows):
            top = head + 22 + n * lh
            rid = f"{i}-r{n}"
            if kind == "cmd":
                pr = e.get("prompt", "$ ")
                if SK:
                    parts.append(f'<div id="{rid}" class="abs" style="left:24px;top:{top}px;white-space:pre;font:500 {size}px/{lh}px var(--mono);color:{SK["cmd"]};'
                                 f'text-shadow:{SK["glow"]}"><span style="color:{SK["prompt"]};font-weight:700">{esc(pr)}</span>{esc(text)}</div>')
                else:
                    parts.append(f'<div id="{rid}" class="abs" style="left:24px;top:{top}px;white-space:pre;font:500 {size}px/{lh}px var(--mono);color:{INK}">'
                                 f'<span style="color:{TONE["tree"]};font-weight:700">{esc(pr)}</span>{highlight(text, "shell")}</div>')
                t = self.when(ln.get("at", e.get("at")), ln.get("delay", 0.0))
                L = max(1, len(text) + 2)
                d = round(min(1.1, L / e.get("cps", 45)), 2)
                js.append(f'tl.fromTo("#{rid}", {{ opacity: 0, clipPath: "inset(0 100% 0 0)" }}, {{ opacity: 1, clipPath: "inset(0 0% 0 0)", duration: {d}, ease: "steps({L})" }}, {t});')
            else:
                tone = (TONE[ln["tone"]] if ln.get("tone") else "#4a4e58") if not SK else (TONE[ln["tone"]] if ln.get("tone") in ("red", "amber2", "paper") else SK["out"])
                parts.append(f'<div id="{rid}" class="abs" style="left:24px;top:{top}px;width:{w - 48}px;white-space:pre;overflow:hidden;'
                             f'font:400 {size}px/{lh}px var(--mono);color:{tone};{("text-shadow:" + SK["glow"]) if SK else ""}">{esc(text) or "&nbsp;"}</div>')
                t = self.when(ln.get("at", e.get("at")), ln.get("delay", 0.0))
                js.append(f'tl.fromTo("#{rid}", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "power2.out" }}, {t});')
            for hl in ln.get("hl", []) if isinstance(ln.get("hl"), list) else ([ln["hl"]] if ln.get("hl") else []):
                ht = TONE[hl.get("tone", "blob")] if isinstance(hl, dict) else TONE["blob"]
                at = hl["at"] if isinstance(hl, dict) else hl
                parts.append(f'<div id="{rid}-hl" class="abs" style="left:10px;top:{top - 2}px;width:{w - 20}px;height:{lh + 4}px;border-radius:8px;'
                             f'background:{ht}22;border-left:5px solid {ht};opacity:0"></div>')
                js.append(f'tl.fromTo("#{rid}-hl", {{ opacity: 0, scaleX: 0, transformOrigin: "0% 50%" }}, {{ opacity: 1, scaleX: 1, duration: 0.35, ease: "power3.out" }}, {self.when(at)});')
        parts.append("</div>")
        self.html.append("".join(parts))
        self.reveal("#" + i, e, motion=e.get("motion", "rise"))
        self.js += js

    def el_files(self, e):
        x, y, w = e["x"], e["y"], e.get("w", 760)
        size = e.get("size", 28)
        rh = e.get("rh", round(size * 1.7))
        for n, r in enumerate(e["rows"]):
            i = self.nid()
            kind = r.get("kind", "file")
            ind = 36 * r.get("depth", 0)
            col = {"dir": TONE["tree"], "tree": TONE["tree"], "blob": TONE["blob"], "commit": TONE["commit"], "tag": TONE["tag"], "ref": TONE["ref"]}.get(kind, MUTED)
            icon = (f'<span class="ficon" style="border-color:{col};background:{col}22;border-radius:{4 if kind in ("dir", "tree") else 3}px;'
                    f'{"width:26px" if kind in ("dir", "tree") else "width:20px"}"></span>')
            note = (f'<span style="position:absolute;right:0;top:0;font:500 {size - 4}px/{rh}px var(--mono);color:{TONE[r.get("tone", "muted")]}">'
                    f'{esc(r["note"])}</span>') if r.get("note") else ""
            guide = "".join(f'<span class="fguide" style="left:{13 + 36 * k}px;height:{rh}px"></span>' for k in range(r.get("depth", 0)))
            self.html.append(f'<div id="{i}" class="abs d" style="left:{x}px;top:{y + n * rh}px;width:{w}px;height:{rh}px">{guide}'
                             f'<div class="abs" style="left:{ind}px;top:0;height:{rh}px;display:flex;align-items:center;gap:14px;'
                             f'font:{600 if kind in ("dir", "tree") else 500} {size}px/1 var(--mono);color:{INK};white-space:nowrap">{icon}{esc(r["name"])}</div>{note}</div>')
            self.reveal("#" + i, dict(r, at=r.get("at", e.get("at")), delay=r.get("delay", 0.05 * n if "at" not in r else 0.0),
                                      out=r.get("out", e.get("out")), dim=r.get("dim", e.get("dim"))), motion="slide")
            if r.get("hl"):
                self.js.append(f'tl.to("#{i}", {{ backgroundColor: "{col}1f", borderRadius: 10, duration: 0.3 }}, {self.when(r["hl"])});')
                self.js.append(f'tl.fromTo("#{i}", {{ scale: 1 }}, {{ scale: 1.04, duration: 0.16, yoyo: true, repeat: 1, ease: "power2.out" }}, {self.when(r["hl"])});')

    def el_dag(self, e):
        gid = self.nid()
        X, Y, R = e.get("x", 0), e.get("y", 0), e.get("r", 30)
        pos = {n["id"]: (X + n["x"], Y + n["y"]) for n in e["nodes"]}
        svg, js = [], []
        for n in e["nodes"]:
            for p in n.get("parents", []):
                (x1, y1), (x2, y2) = pos[n["id"]], pos[p]
                a = math.atan2(y2 - y1, x2 - x1)
                sx, sy = x1 + R * math.cos(a), y1 + R * math.sin(a)
                ex, ey = x2 - (R + 6) * math.cos(a), y2 - (R + 6) * math.sin(a)
                if abs(y1 - y2) < 2:
                    d = f"M{sx:.1f} {sy:.1f} L{ex:.1f} {ey:.1f}"
                else:  # metro-map bend: horizontal, 45-degree run, horizontal
                    mx = (x1 + x2) / 2
                    sx, sy, ex, ey = x1 + (R if x2 > x1 else -R), y1, x2 + (-(R + 6) if x2 > x1 else R + 6), y2
                    d = f"M{sx:.1f} {sy:.1f} C{mx:.1f} {y1:.1f} {mx:.1f} {y2:.1f} {ex:.1f} {ey:.1f}"
                L = math.hypot(ex - sx, ey - sy) * 1.4 + 40
                pid = f"{gid}-p{n['id']}{p}"
                ha = math.atan2(ey - (y1 if abs(y1 - y2) >= 2 else sy), ex - sx) if abs(y1 - y2) < 2 else (0 if x2 > x1 else math.pi)
                h0 = (ex - 14 * math.cos(ha - 0.5), ey - 14 * math.sin(ha - 0.5))
                h1 = (ex - 14 * math.cos(ha + 0.5), ey - 14 * math.sin(ha + 0.5))
                col = TONE[n.get("edge", "muted")]
                svg.append(f'<path id="{pid}" d="{d} M{h0[0]:.1f} {h0[1]:.1f} L{ex:.1f} {ey:.1f} L{h1[0]:.1f} {h1[1]:.1f}" stroke="{col}" stroke-width="4" '
                           f'fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" opacity="0"/>')
                t = self.when(n.get("at", e.get("at")), n.get("delay", 0.0))
                js.append(f'tl.set("#{pid}", {{ opacity: 1 }}, ({t}) + 0.15);')
                js.append(f'tl.fromTo("#{pid}", {{ strokeDashoffset: {L:.0f} }}, {{ strokeDashoffset: 0, duration: 0.55, ease: "power2.inOut" }}, ({t}) + 0.15);')
                if n.get("out", e.get("out")):
                    js.append(f'tl.to("#{pid}", {{ opacity: 0, duration: 0.3 }}, {self.when(n.get("out", e.get("out")))});')
        self.html.append(f'<div id="{gid}" class="abs" data-layout-ignore style="left:0;top:0;width:{self.W}px;height:{self.H}px;pointer-events:none">'
                         f'<svg width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}">{"".join(svg)}</svg></div>')
        for n in e["nodes"]:
            i = self.nid()
            cx, cy = pos[n["id"]]
            tone = n.get("tone", "commit")
            lab = (f'<div class="abs" style="left:{-120 + R}px;top:{2 * R + 12}px;width:240px;text-align:center;font:600 22px/1.2 var(--mono);color:{TONE[tone]}">'
                   f'{esc(n.get("label", ""))}</div>') if n.get("label") else ""
            sub = (f'<div class="abs" style="left:{-130 + R}px;top:{2 * R + 42}px;width:260px;text-align:center;font:400 20px/1.25 var(--sans);color:{MUTED}">'
                   f'{esc(n["sub"])}</div>') if n.get("sub") else ""
            self.html.append(f'<div id="{i}" class="abs d" style="left:{cx - R}px;top:{cy - R}px;width:{2 * R}px;height:{2 * R}px">'
                             f'<div class="abs dagdot" style="inset:0;border-color:{TONE[tone]};background:{FILL[tone].replace("0.1", "0.3")}"></div>{lab}{sub}</div>')
            self.reveal("#" + i, dict(n, at=n.get("at", e.get("at")), out=n.get("out", e.get("out"))), motion="pop")
        self.js += js
        for r in e.get("refs", []):
            i = self.nid()
            tone = r.get("tone", "ref")
            cx, cy = pos[r["node"]]
            pw = 26 + 16 * len(r["name"])
            dy = (-(R + 62) if r.get("side", "up") == "up" else R + 96) + r.get("lift", 0)
            self.html.append(f'<div id="{i}" class="abs d refpill" style="left:{cx - pw / 2:.0f}px;top:{cy + dy:.0f}px;width:{pw}px;'
                             f'border-color:{TONE[tone]};color:{TONE[tone]};background:{FILL[tone]}">{esc(r["name"])}'
                             f'<span class="refstem" style="background:{TONE[tone]};{"top:46px" if dy < 0 else "bottom:46px"}"></span></div>')
            self.reveal("#" + i, dict(r, out=r.get("out", e.get("out"))), motion="pop")
            for mv in r.get("moves", []):
                nx, ny = pos[mv["node"]]
                self.js.append(f'tl.to("#{i}", {{ x: {nx - cx:.0f}, y: {ny - cy:.0f}, duration: 0.6, ease: "power3.inOut" }}, {self.when(mv["at"])});')

    def el_marker(self, e):
        i = self.nid()
        x, y, w, h = e["x"], e["y"], e["w"], e["h"]
        col = TONE[e.get("tone", "commit")]
        st = e.get("style", "circle")
        if st == "circle":  # a slightly open, hand-drawn loop
            cx, cy, rx, ry = w / 2, h / 2, w / 2, h / 2
            pts = []
            for k in range(0, 59):
                a = -2.6 + k * (2 * math.pi + 0.5) / 58
                wob = 1 + 0.035 * math.sin(k * 1.7)
                pts.append(f"{cx + rx * wob * math.cos(a):.1f} {cy + ry * wob * math.sin(a):.1f}")
            d = "M" + " L".join(pts)
            L = math.pi * (rx + ry) * 1.15
        elif st == "underline":
            d = f"M4 {h - 6} C{w * 0.3:.0f} {h - 12} {w * 0.7:.0f} {h} {w - 4} {h - 8}"
            L = w * 1.1
        else:
            d = f"M6 8 L{w - 4} 4 L{w - 8} {h - 6} L4 {h - 2} Z"
            L = 2 * (w + h) * 1.05
        self.html.append(f'<div id="{i}" class="abs" data-layout-ignore style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;opacity:0">'
                         f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="overflow:visible"><path id="{i}-p" d="{d}" stroke="{col}" '
                         f'stroke-width="{e.get("stroke", 5)}" fill="none" stroke-linecap="round" stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}"/></svg></div>')
        t = self.when(e.get("at"), e.get("delay", 0.0))
        self.shown.append("#" + i)
        self.js.append(f'tl.set("#{i}", {{ opacity: 1 }}, {t});')
        self.js.append(f'tl.fromTo("#{i}-p", {{ strokeDashoffset: {L:.0f} }}, {{ strokeDashoffset: 0, duration: 0.55, ease: "power2.out" }}, {t});')
        if e.get("out"):
            self.js.append(f'tl.to("#{i}", {{ opacity: 0, duration: 0.3 }}, {self.when(e["out"])});')


    # ---- more illustrations (episodes 02-04)
    def num(self, at):
        """Seconds for a cue (numbers as given; spoken words via the build's resolver), or None."""
        if at is None:
            return 0.5
        if isinstance(at, (int, float)):
            return float(at)
        if self.tfun:
            phrase, nth = (at, 0) if isinstance(at, str) else (at[0], at[1])
            return self.tfun(phrase, nth)
        return None

    def el_swap(self, e):
        """One slot whose text changes at cues: states [{text, at, tone}]; each state replaces the one before."""
        sts = e["states"]
        ids = []
        for k, st in enumerate(sts):
            i = self.nid()
            ids.append(i)
            font = "var(--mono)" if e.get("font", "mono") == "mono" else "var(--sans)"
            tone = TONE[st.get("tone", e.get("tone", "ink"))]
            bg = f"background:{FILL[st.get('tone', e.get('tone', 'ink'))]};border:2px solid {tone};border-radius:10px;" if e.get("boxed") else ""
            self.html.append(f'<div id="{i}" class="abs d" style="left:{e["x"]}px;top:{e["y"]}px;width:{e.get("w", 400)}px;height:{e.get("h", 60)}px;'
                             f'display:flex;align-items:center;justify-content:{ {"left": "flex-start", "center": "center", "right": "flex-end"}[e.get("align", "center")] };'
                             f'padding:0 14px;{bg}font:{e.get("weight", 600)} {e.get("size", 28)}px/1.15 {font};color:{tone};white-space:pre">{_html.escape(st["text"])}</div>')
            nxt = sts[k + 1].get("at") if k + 1 < len(sts) else e.get("out")
            t = self.when(st.get("at", e.get("at")))
            tn, nn = num(self, st.get("at", e.get("at"))), (num(self, nxt) if nxt is not None else None)
            if tn is not None and nn is not None and nn < tn + 0.6:  # a cue that comes too early: keep each state on screen a moment
                nxt = tn + 0.6
            self.shown.append("#" + i)
            if k == 0:
                self.js.append(f'tl.fromTo("#{i}", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {t});')
            else:  # flip in like a split-flap card
                self.js.append(f'tl.fromTo("#{i}", {{ opacity: 0, rotationX: -80, transformPerspective: 800, transformOrigin: "50% 0%" }}, '
                               f'{{ opacity: 1, rotationX: 0, duration: 0.4, ease: "back.out(1.6)" }}, {t});')
            if nxt is not None:
                self.js.append(f'tl.to("#{i}", {{ opacity: 0, rotationX: 70, transformPerspective: 800, transformOrigin: "50% 100%", duration: 0.25, ease: "power2.in" }}, ({self.when(nxt)}) - 0.05);')

    def el_matrix(self, e):
        """Columns (e.g. HEAD / index / working tree) x rows (files); every cell is a swap with its own states."""
        x0, y0 = e["x"], e["y"]
        lw, rh = e.get("label_w", 260), e.get("rh", 84)
        cols = e["cols"]
        cx = x0 + lw
        for c in cols:
            i = self.nid()
            t = c.get("tone", "ink")
            self.html.append(f'<div id="{i}" class="abs d" style="left:{cx}px;top:{y0}px;width:{c["w"] - 16}px;height:64px;border-radius:12px;'
                             f'background:{TONE[t]};color:#f3eee5;display:flex;align-items:center;justify-content:center;font:700 26px/1 var(--mono);'
                             f'letter-spacing:.06em">{_html.escape(c["title"])}</div>')
            self.reveal("#" + i, {"at": c.get("at", e.get("at")), "out": e.get("out")}, motion="pop")
            cx += c["w"]
        for r_, lab in enumerate(e.get("rows", [])):
            i = self.nid()
            ry = y0 + 84 + r_ * rh
            self.html.append(f'<div id="{i}" class="abs d" style="left:{x0}px;top:{ry}px;width:{lw - 20}px;height:{rh - 14}px;display:flex;align-items:center;'
                             f'font:600 28px/1 var(--mono);color:{INK}">{_html.escape(lab)}</div>')
            self.reveal("#" + i, {"at": e.get("at"), "out": e.get("out")}, motion="slide")
            cx = x0 + lw
            for c_, c in enumerate(cols):
                sts = e["cells"][r_][c_]
                if sts:
                    el_swap(self, {"x": cx, "y": ry, "w": c["w"] - 16, "h": rh - 14, "size": e.get("size", 26), "boxed": True,
                                   "states": sts, "out": e.get("out"), "align": "center"})
                cx += c["w"]

    def el_hexdump(self, e):
        """A row of bytes with labelled groups (file headers): {"bytes": "50 41 43 4b …", "groups": [{from, to, label, tone, at}]}."""
        bs = e["bytes"].split()
        cw, gap = e.get("cell", 64), e.get("gap", 8)
        ch = e.get("cell_h", cw)
        size = e.get("size", 26)
        x0, y0 = e["x"], e["y"]
        for k, b in enumerate(bs):
            i = self.nid()
            tone = "muted"
            for g in e.get("groups", []):
                if g["from"] <= k <= g["to"]:
                    tone = g.get("tone", "blob")
            self.html.append(f'<div id="{i}" class="abs d" style="left:{x0 + k * (cw + gap)}px;top:{y0}px;width:{cw}px;height:{ch}px;border-radius:10px;'
                             f'border:2px solid {TONE[tone]};background:{FILL[tone]};color:{TONE[tone]};display:flex;align-items:center;justify-content:center;'
                             f'font:700 {size}px/1 var(--mono)">{_html.escape(b)}</div>')
            self.reveal("#" + i, {"at": e.get("at"), "delay": 0.03 * k, "out": e.get("out")}, motion="pop")
        for g in e.get("groups", []):
            i = self.nid()
            gx = x0 + g["from"] * (cw + gap)
            gw = (g["to"] - g["from"] + 1) * (cw + gap) - gap
            self.html.append(f'<div id="{i}" class="abs d" style="left:{gx}px;top:{y0 + ch + 12}px;width:{gw}px;border-top:4px solid {TONE[g.get("tone", "blob")]};'
                             f'padding-top:10px;text-align:center;font:600 {e.get("label_size", 22)}px/1.25 var(--mono);color:{TONE[g.get("tone", "blob")]}">{_html.escape(g["label"])}</div>')
            self.reveal("#" + i, {"at": g.get("at", e.get("at")), "out": e.get("out")}, motion="rise")
        if e.get("ascii"):
            i = self.nid()
            self.html.append(f'<div id="{i}" class="abs d" style="left:{x0 + len(bs) * (cw + gap) + 20}px;top:{y0}px;height:{ch}px;display:flex;align-items:center;'
                             f'font:700 {size + 4}px/1 var(--mono);color:{INK};letter-spacing:.1em">{_html.escape(e["ascii"])}</div>')
            self.reveal("#" + i, {"at": e.get("ascii_at", e.get("at")), "out": e.get("out")}, motion="rail")

    def el_delta(self, e):
        """Delta compression: a base bar, a target bar; copy runs link back to the base (svg bands), inserts are new bytes."""
        x0, y0, W = e["x"], e["y"], e.get("w", 1600)
        total = sum(s["len"] for s in e["base"])
        sc = W / total
        bh = e.get("bh", 70)
        gap = e.get("gap", 170)
        gid = self.nid()
        # base
        bx = x0
        for s in e["base"]:
            i = self.nid()
            self.html.append(f'<div id="{i}" class="abs d" style="left:{bx:.0f}px;top:{y0}px;width:{s["len"] * sc - 4:.0f}px;height:{bh}px;border-radius:10px;'
                             f'background:{FILL[s.get("tone", "blob")]};border:2px solid {TONE[s.get("tone", "blob")]};display:flex;align-items:center;justify-content:center;'
                             f'font:600 22px/1 var(--mono);color:{TONE[s.get("tone", "blob")]};overflow:hidden;white-space:nowrap">{_html.escape(s.get("text", ""))}</div>')
            self.reveal("#" + i, {"at": e.get("at"), "out": e.get("out")}, motion="rail")
            bx += s["len"] * sc
        lab = e.get("labels", ["base (stored whole)", "target (stored as a delta)"])
        for k, (ly, txt) in enumerate(((y0 - 40, lab[0]), (y0 + bh + gap + bh + 14, lab[1]))):
            i = self.nid()
            self.html.append(f'<div id="{i}" class="lbl d" style="left:{x0}px;top:{ly}px">{_html.escape(txt)}</div>')
            self.reveal("#" + i, {"at": e.get("at") if k == 0 else e.get("target_at", e.get("at")), "out": e.get("out")}, motion="fade")
        # target
        tx = x0
        svg = []
        ty = y0 + bh + gap
        for n, s in enumerate(e["target"]):
            i = self.nid()
            w = s["len"] * sc
            kind = s.get("kind", "copy")
            tone = "tree" if kind == "copy" else "commit"
            self.html.append(f'<div id="{i}" class="abs d" style="left:{tx:.0f}px;top:{ty}px;width:{w - 4:.0f}px;height:{bh}px;border-radius:10px;'
                             f'background:{FILL[tone]};border:2px solid {TONE[tone]};display:flex;align-items:center;justify-content:center;'
                             f'font:700 22px/1 var(--mono);color:{TONE[tone]};overflow:hidden;white-space:nowrap">{_html.escape(s.get("text", "copy" if kind == "copy" else "insert"))}</div>')
            at = s.get("at", e.get("target_at", e.get("at")))
            self.reveal("#" + i, {"at": at, "delay": s.get("delay", 0.0), "out": e.get("out")}, motion="pop")
            if kind == "copy":
                fx = x0 + s["from"] * sc
                pid = f"{gid}-b{n}"
                svg.append(f'<path id="{pid}" d="M{fx:.0f} {y0 + bh} L{fx + w - 4:.0f} {y0 + bh} L{tx + w - 4:.0f} {ty} L{tx:.0f} {ty} Z" fill="{TONE["tree"]}" opacity="0"/>')
                self.js.append(f'tl.fromTo("#{pid}", {{ opacity: 0 }}, {{ opacity: 0.16, duration: 0.45 }}, ({self.when(at, s.get("delay", 0.0))}) + 0.1);')
                if e.get("out"):
                    self.js.append(f'tl.to("#{pid}", {{ opacity: 0, duration: 0.3 }}, {self.when(e["out"])});')
            tx += w
        self.html.insert(0, f'<div id="{gid}" class="abs" data-layout-ignore style="left:0;top:0;width:{self.W}px;height:{self.H}px">'
                            f'<svg width="{self.W}" height="{self.H}">{"".join(svg)}</svg></div>')

    def el_bsearch(self, e):
        """Binary search over a sorted list drawn as ticks: a window bracket halves each step until the target is hit."""
        items = e["items"]
        n = len(items)
        x0, y0, H = e["x"], e["y"], e.get("h", 620)
        tgt = items.index(e["target"])
        rh = H / n
        gid = self.nid()
        ticks = "".join(f'<div class="abs" style="left:0;top:{k * rh:.2f}px;width:{60 if k != tgt else 90}px;height:{max(1.5, rh - 1.5):.2f}px;'
                        f'background:{TONE["blob"] if k == tgt else "rgba(46,50,60,.28)"}"></div>' for k in range(n))
        self.html.append(f'<div id="{gid}" class="abs d" style="left:{x0}px;top:{y0}px;width:120px;height:{H}px">{ticks}'
                         f'<div id="{gid}-win" class="abs" style="left:-14px;top:0;width:118px;height:{H}px;border:4px solid {TONE["ref"]};border-radius:8px;'
                         f'background:{FILL["ref"]};transform-origin:50% 0%;opacity:0"></div>'
                         f'<div id="{gid}-mid" class="abs" style="left:-22px;top:0;width:134px;height:4px;background:{TONE["commit"]};opacity:0"></div></div>')
        lab = f'{gid}-lab'
        self.html.append(f'<div id="{lab}" class="abs" style="left:{x0 + 150}px;top:{y0}px;width:{e.get("label_w", 560)}px;opacity:0;'
                         f'font:600 26px/1.3 var(--mono);color:{INK}"></div>')
        self.reveal("#" + gid, e, motion="rise")
        lo, hi, steps = 0, n - 1, []
        while lo <= hi:
            mid = (lo + hi) // 2
            steps.append((lo, hi, mid))
            if mid == tgt:
                break
            lo, hi = (mid + 1, hi) if mid < tgt else (lo, mid - 1)
        t0 = self.when(e.get("search_at", e.get("at")))
        every = e.get("every", 1.0)
        self.js.append(f'tl.set("#{gid}-win", {{ opacity: 1 }}, {t0});tl.set("#{gid}-mid", {{ opacity: 1 }}, {t0});tl.set("#{lab}", {{ opacity: 1 }}, {t0});')
        texts = []
        for k, (lo, hi, mid) in enumerate(steps):
            tk = f"({t0}) + {k * every:.2f}"
            self.js.append(f'tl.to("#{gid}-win", {{ y: {lo * rh:.1f}, scaleY: {(hi - lo + 1) / n:.4f}, duration: 0.5, ease: "power3.inOut" }}, {tk});')
            self.js.append(f'tl.to("#{gid}-mid", {{ y: {mid * rh + rh / 2:.1f}, duration: 0.5, ease: "power3.inOut" }}, {tk});')
            verdict = "found it" if mid == tgt else ("go down" if mid < tgt else "go up")
            texts.append((tk, f"step {k + 1}: {hi - lo + 1} left\nmiddle = {items[mid]}\n{verdict}"))
        self.js.append(f'(() => {{ const el = document.getElementById("{lab}"); const T = {json.dumps([t for _, t in texts])}; const p = {{ v: 0 }};'
                       f'tl.fromTo(p, {{ v: 0 }}, {{ v: {len(texts) - 1}, duration: {(len(texts) - 1) * every:.2f}, ease: "steps({max(1, len(texts) - 1)})", '
                       f'onUpdate: () => {{ el.innerText = T[Math.round(p.v)]; }} }}, {t0}); }})();')
        self.steps_count = len(steps)
        if e.get("out"):
            self.js.append(f'tl.to(["#{gid}", "#{lab}"], {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')

    def el_assemble(self, e):
        """depth-scatter-assemble: N object chips float scattered in depth (loose objects), then fly into one pack bar."""
        n = e["n"]
        x0, y0, W, H = e.get("x", 160), e.get("y", 180), e.get("w", 1600), e.get("h", 600)
        cw, ch = e.get("cw", 70), e.get("ch", 40)
        px, py, pw = e.get("pack_x", 460), e.get("pack_y", 380), e.get("pack_w", 1000)
        tones = e.get("tones", ["commit", "tree", "blob"])
        gid = self.nid()
        self.html.append(f'<div id="{gid}-pk" class="abs" style="left:{px - 16}px;top:{py - 16}px;width:{pw + 32}px;height:{ch + 32}px;border-radius:16px;'
                         f'border:4px solid {INK};background:rgba(46,50,60,.06);opacity:0"></div>')
        t_in = self.when(e.get("at"))
        t_pk = self.when(e["pack"]) if e.get("pack") else None
        cols = max(1, int(pw // (cw * 0.5)))
        for k in range(n):
            # deterministic scatter
            h = (k * 2654435761) % 2 ** 32
            sx = x0 + (h % 1000) / 1000 * (W - cw)
            sy = y0 + ((h >> 10) % 1000) / 1000 * (H - ch)
            rot = ((h >> 20) % 60) - 30
            z = 0.6 + ((h >> 5) % 100) / 100 * 0.8
            tone = tones[k % len(tones)]
            i = f"{gid}-c{k}"
            self.html.append(f'<div id="{i}" class="abs" style="left:{sx:.0f}px;top:{sy:.0f}px;width:{cw}px;height:{ch}px;border-radius:7px;'
                             f'background:{FILL[tone]};border:2px solid {TONE[tone]};opacity:0"></div>')
            self.js.append(f'tl.fromTo("#{i}", {{ opacity: 0, scale: {z * 1.6:.2f}, rotation: {rot}, z: 0 }}, {{ opacity: {0.35 + z * 0.4:.2f}, scale: {z:.2f}, rotation: {rot}, '
                           f'duration: 0.6, ease: "power3.out" }}, ({t_in}) + {0.01 * k:.2f});')
            self.js.append(f'tl.to("#{i}", {{ y: "+={((h >> 3) % 30) - 15}", duration: 2.4, ease: "sine.inOut", yoyo: true, repeat: 1 }}, ({t_in}) + 0.7);')
            if t_pk:
                c = k % cols
                tx = px + c * (pw - cw * 0.5) / max(1, cols - 1)
                self.js.append(f'tl.to("#{i}", {{ x: {tx - sx:.0f}, y: {py - sy:.0f}, rotation: 0, scale: 0.55, opacity: 0.9, duration: 0.8, ease: "power3.inOut" }}, ({t_pk}) + {0.006 * k:.3f});')
        if t_pk:
            self.js.append(f'tl.to("#{gid}-pk", {{ opacity: 1, duration: 0.4 }}, ({t_pk}) + 0.7);')
        if e.get("out"):
            sel = ",".join([f"#{gid}-c{k}" for k in range(n)] + [f"#{gid}-pk"])
            self.js.append(f'tl.to({json.dumps(sel)}, {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')

    def el_split(self, e):
        """split-tilt-cards: two cards tilt toward each other from opposite sides, for a side-by-side comparison."""
        y, h = e.get("y", 220), e.get("h", 360)
        for side, c in (("l", e["left"]), ("r", e["right"])):
            i = self.nid()
            x = 160 if side == "l" else 1000
            t = c.get("tone", "ref")
            lines = "".join(f'<div style="margin-top:10px">{self.fmt(l)}</div>' for l in c.get("lines", []))
            self.html.append(f'<div id="{i}" class="panel d" style="left:{x}px;top:{y}px;width:760px;height:{h}px;border-color:{TONE[t]};background:{FILL[t]};padding:30px 34px">'
                             f'<div style="font:700 38px/1.1 var(--mono);color:{TONE[t]}">{self.fmt(c["title"])}</div>'
                             f'<div style="margin-top:16px;font:400 28px/1.35 var(--mono);color:{INK}">{lines}</div></div>')
            rot = 9 if side == "l" else -9
            t0 = self.when(c.get("at", e.get("at")))
            self.shown.append("#" + i)
            self.js.append(f'tl.fromTo("#{i}", {{ opacity: 0, x: {-200 if side == "l" else 200}, rotationY: {rot * 3}, transformPerspective: 1400 }}, '
                           f'{{ opacity: 1, x: 0, rotationY: {rot}, duration: 0.8, ease: "power3.out" }}, {t0});')
            self.js.append(f'tl.to("#{i}", {{ rotationY: {rot * 0.4:.1f}, y: -8, duration: 2.6, ease: "sine.inOut", yoyo: true, repeat: 1 }}, ({t0}) + 0.8);')
            if e.get("out"):
                self.js.append(f'tl.to("#{i}", {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')


    def el_post(self, e):
        """A Usenet post or mailing-list email: header lines (From/Newsgroups/Subject/Date) over a monospace body."""
        i = self.nid()
        x, y, w = e["x"], e["y"], e.get("w", 900)
        size = e.get("size", 24)
        lh = round(size * 1.5)
        hdr = e.get("headers", [])
        body = e.get("body", "").split("\n")
        skin = e.get("skin", "paper")
        bg, ink, key, rule = {"paper": ("#f6f1e4", INK, TONE["ref"], LINE), "crt": ("#07110a", "#7cff9b", "#4c8f5f", "#1d3a27"),
                              "mail": ("#fbf8f2", INK, TONE["commit"], LINE)}[skin]
        h = e.get("h", 28 + lh * len(hdr) + 20 + lh * len(body) + 28)
        rows = "".join(f'<div style="white-space:pre"><span style="color:{key};font-weight:700">{esc(k)}:</span> {esc(v)}</div>' for k, v in hdr)
        lines = "".join(f'<div id="{i}-b{n}" style="white-space:pre;opacity:0">{esc(l) or "&nbsp;"}</div>' for n, l in enumerate(body))
        self.html.append(f'<div id="{i}" class="panel d" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{bg};border-color:{rule};padding:24px 30px;'
                         f'font:400 {size}px/{lh}px var(--mono);color:{ink};overflow:hidden;transform:rotate({e.get("rot", 0)}deg)">'
                         f'{rows}<div style="height:2px;background:{rule};margin:10px 0 8px"></div>{lines}</div>')
        if e.get("label"):
            li = self.nid()
            self.html.append(f'<div id="{li}" class="lbl d" style="left:{x}px;top:{y + h + 12}px">{esc(e["label"])}</div>')
            self.reveal("#" + li, e, motion="fade")
        self.reveal("#" + i, e, motion=e.get("motion", "flip"))
        t = self.when(e.get("body_at", e.get("at")), e.get("delay", 0.0))
        self.js.append(f'tl.fromTo("#{i} [id^={i}-b]", {{ opacity: 0, x: -10 }}, {{ opacity: 1, x: 0, duration: 0.25, stagger: 0.12, ease: "power2.out" }}, ({t}) + 0.5);')

    def el_dialog(self, e):
        """A late-90s desktop dialog box (generic, not any one product): title bar, icon, message, buttons."""
        i = self.nid()
        x, y, w, h = e["x"], e["y"], e.get("w", 760), e.get("h", 300)
        icon = {"lock": "🔒", "warn": "!", "stop": "×", "info": "i"}.get(e.get("icon", "warn"), "!")
        ic_bg = {"warn": "#e0b020", "stop": "#c8321e", "info": "#2a5ec8", "lock": "#e0b020"}.get(e.get("icon", "warn"))
        btns = "".join(f'<div style="min-width:130px;padding:8px 16px;background:#d4d0c8;box-shadow:inset -2px -2px 0 #404040,inset 2px 2px 0 #fff,inset -3px -3px 0 #808080;'
                       f'text-align:center;font:400 22px/1 Inter,sans-serif;color:#000">{esc(b)}</div>' for b in e.get("buttons", ["OK"]))
        self.html.append(
            f'<div id="{i}" class="abs d" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#d4d0c8;'
            f'box-shadow:inset -2px -2px 0 #404040,inset 2px 2px 0 #fff,inset -3px -3px 0 #808080,0 24px 50px rgba(0,0,0,.25)">'
            f'<div style="position:absolute;left:4px;top:4px;right:4px;height:38px;background:linear-gradient(90deg,#0a246a,#a6caf0);'
            f'display:flex;align-items:center;padding:0 12px;font:700 22px/1 Inter,sans-serif;color:#fff">{esc(e.get("title", "Error"))}</div>'
            f'<div style="position:absolute;left:30px;top:76px;width:64px;height:64px;border-radius:50%;background:{ic_bg};color:#fff;'
            f'display:flex;align-items:center;justify-content:center;font:900 40px/1 Inter,sans-serif">{icon if icon != "🔒" else "!"}</div>'
            f'<div style="position:absolute;left:120px;top:72px;right:30px;font:400 26px/1.4 Inter,sans-serif;color:#000">{self.fmt(e["text"])}</div>'
            f'<div style="position:absolute;left:0;right:0;bottom:26px;display:flex;justify-content:center;gap:20px">{btns}</div></div>')
        self.reveal("#" + i, e, motion=e.get("motion", "pop"))
        if e.get("shake"):
            self.js.append(f'tl.fromTo("#{i}", {{ x: 0 }}, {{ x: 10, duration: 0.05, yoyo: true, repeat: 5, ease: "none" }}, {self.when(e["shake"])});')


    def el_branchline(self, e):
        """The series as a git history (style A): the episode is a branch off main; its chapters are commits; it merges back.
        {"num": "03", "branch": "ep/03-the-index", "commits": [[hash, title], ...], "merge_hash": "55ad5ba", "mode": "start"|"end",
         "at", "branch_at", "fill_at", "fill_every", "merge_at", "labels": [chapter indexes to label]}"""
        gid = self.nid()
        W, H = self.W, self.H
        MY, BY = e.get("main_y", 800), e.get("branch_y", 470)
        num = int(e["num"])
        past = {1: TONE["blob"], 2: TONE["ref"], 3: TONE["tree"], 4: TONE["tag"], 5: TONE["green"]}
        teal, ink, muted, red = past.get(num, TONE["tree"]), INK, MUTED, TONE["commit"]  # the branch wears its episode's colour
        stx = {num - 2: 190, num - 1: 360, num: 1600, num + 1: 1740}
        cm = e["commits"]
        n = len(cm)
        bx0, bx1 = 560, 1440
        xs = [bx0 + (bx1 - bx0) * i / (n - 1) for i in range(n)]
        x0 = stx[num - 1] + 50
        mx = stx[num]
        end = e.get("mode") == "end"
        svg, html_, js = [], [], []
        t_at = self.when(e.get("at"))
        t_br = self.when(e.get("branch_at", e.get("at")))
        # main line and stations
        svg.append(f'<line id="{gid}-main" x1="110" y1="{MY}" x2="1810" y2="{MY}" stroke="{ink}" stroke-width="8" stroke-linecap="round" opacity="0"/>')
        js.append(f'tl.fromTo("#{gid}-main", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {t_at});')
        for k, x in stx.items():
            if k < 1:
                continue
            col = past.get(k, muted)
            merged = k < num or (k == num and end)
            sid = f"{gid}-st{k}"
            if merged:
                svg.append(f'<circle id="{sid}" cx="{x}" cy="{MY}" r="18" fill="{col}" stroke="{ink}" stroke-width="3" opacity="0"/>')  # a merge commit: a plain circle
            else:
                svg.append(f'<circle id="{sid}" cx="{x}" cy="{MY}" r="16" fill="#e5dfd2" stroke="{ink if k == num else muted}" stroke-width="5" opacity="0"/>')
            if not (k == num and end):
                js.append(f'tl.fromTo("#{sid}", {{ opacity: 0 }}, {{ opacity: {1 if k <= num else 0.5}, duration: 0.3 }}, ({t_at}) + {0.25 + 0.08 * k:.2f});')
            html_.append(f'<div id="{sid}-l" class="abs" style="left:{x - 60}px;top:{MY + 34}px;width:120px;text-align:center;font:700 24px/1 var(--mono);'
                         f'color:{col if merged else muted};opacity:0">{k:02d}</div>')
            js.append(f'tl.fromTo("#{sid}-l", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, ({t_at}) + {0.3 + 0.08 * k:.2f});')
        # the branch leaving main
        L = 700
        svg.append(f'<path id="{gid}-out" d="M{x0} {MY} C{x0 + 90} {MY} {x0 + 60} {BY} {bx0} {BY}" fill="none" stroke="{teal}" stroke-width="7" '
                   f'stroke-dasharray="{L}" stroke-dashoffset="{L}"/>')
        js.append(f'tl.fromTo("#{gid}-out", {{ strokeDashoffset: {L} }}, {{ strokeDashoffset: 0, duration: 0.7, ease: "power2.inOut" }}, {t_br});')
        # ghost track to the merge point
        svg.append(f'<path id="{gid}-ghost" d="M{bx0} {BY} L{bx1} {BY} C{mx - 60} {BY} {mx - 40} {MY} {mx} {MY}" fill="none" stroke="{teal}" stroke-width="4" '
                   f'stroke-dasharray="4 14" stroke-linecap="round" opacity="0"/>')
        js.append(f'tl.fromTo("#{gid}-ghost", {{ opacity: 0 }}, {{ opacity: 0.55, duration: 0.6 }}, ({t_br}) + 0.6);')
        # solid track grows with the commits
        TL = bx1 - bx0
        svg.append(f'<line id="{gid}-track" x1="{bx0}" y1="{BY}" x2="{bx1}" y2="{BY}" stroke="{teal}" stroke-width="7" stroke-dasharray="{TL}" stroke-dashoffset="{TL}"/>')
        filled = n if end else 1
        t_fill = self.when(e.get("fill_at", e.get("branch_at", e.get("at"))))
        every = e.get("fill_every", 0.35)
        for i, x in enumerate(xs):
            cid = f"{gid}-c{i}"
            svg.append(f'<circle id="{cid}-g" cx="{x}" cy="{BY}" r="9" fill="#e5dfd2" stroke="{teal}" stroke-width="4" opacity="0"/>')
            svg.append(f'<circle id="{cid}" cx="{x}" cy="{BY}" r="13" fill="{teal}" stroke="{teal}" stroke-width="4" opacity="0" style="transform-origin:{x}px {BY}px"/>')
            js.append(f'tl.fromTo("#{cid}-g", {{ opacity: 0 }}, {{ opacity: 0.55, duration: 0.25 }}, ({t_br}) + {0.7 + 0.03 * i:.2f});')
            if i < filled:
                ti = f"({t_fill}) + {(0.75 if not end else 0) + every * i:.2f}" if end or i else f"({t_br}) + 0.7"
                js.append(f'tl.fromTo("#{cid}", {{ opacity: 0, attr: {{ r: 2 }} }}, {{ opacity: 1, attr: {{ r: 13 }}, duration: 0.3, ease: "back.out(2.5)" }}, {ti});')
        last = xs[filled - 1]
        frac = (last - bx0) / (bx1 - bx0)
        t_last = f"({t_fill}) + {every * (filled - 1):.2f}" if end else f"({t_br}) + 0.7"
        if frac > 0:
            js.append(f'tl.fromTo("#{gid}-track", {{ strokeDashoffset: {TL} }}, {{ strokeDashoffset: {TL * (1 - frac):.1f}, duration: {max(0.3, every * (filled - 1)):.2f}, ease: "none" }}, {t_fill if end else t_br});')
        # chapter labels
        for i in e.get("labels", []):
            lid = f"{gid}-t{i}"
            html_.append(f'<div id="{lid}" class="abs" data-layout-allow-overlap style="left:{xs[i] - 12}px;top:{BY - 30}px;transform:rotate(-38deg);transform-origin:0 100%;white-space:nowrap;'
                         f'font:500 20px/1 var(--sans);color:{ink};opacity:0">{_html.escape(cm[i][1])}</div>')
            js.append(f'tl.to("#{lid}", {{ opacity: {1 if (end or i == 0) else 0.55}, duration: 0.3 }}, ({t_br}) + {0.8 + 0.05 * i:.2f});')
        # big branch pill and HEAD, riding on the newest commit
        bp = f"{gid}-bp"
        hp = f"{gid}-hp"
        px0 = xs[0] - 60
        html_.append(f'<div id="{bp}" class="abs" style="left:{px0}px;top:{BY + 44}px;height:76px;border-radius:38px;padding:0 30px;border:5px solid {teal};'
                     f'color:{teal};background:#f1ece2;display:flex;align-items:center;font:700 40px/1 var(--mono);white-space:nowrap;opacity:0">{_html.escape(e["branch"])}</div>')
        html_.append(f'<div id="{hp}" class="abs" style="left:{px0}px;top:{BY + 136}px;height:56px;border-radius:28px;padding:0 22px;border:4px solid {red};'
                     f'color:{red};background:#f1ece2;display:flex;align-items:center;font:700 30px/1 var(--mono);opacity:0">HEAD</div>')
        js.append(f'tl.fromTo(["#{bp}", "#{hp}"], {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.8)", stagger: 0.12 }}, ({t_br}) + 0.9);')
        if end:
            dx = min(last - 60, 1180) - px0
            js.append(f'tl.to(["#{bp}", "#{hp}"], {{ x: {dx:.0f}, duration: {max(0.3, every * (filled - 1)):.2f}, ease: "none" }}, {t_fill});')
        # the commit callout
        ci = filled - 1 if end else 0
        cx = max(96, min(xs[ci] - 260, 1180))
        co = f"{gid}-co"
        html_.append(f'<div id="{co}" class="abs" style="left:{cx}px;top:{BY - 250}px;padding:14px 22px;border-radius:14px;background:{ink};color:#f1ece2;'
                     f'font:600 30px/1.2 var(--mono);font-variant-ligatures:none;white-space:nowrap;box-shadow:0 16px 36px rgba(0,0,0,.18);opacity:0">'
                     f'<span style="color:#e0a93a">{cm[ci][0]}</span> {_html.escape(cm[ci][1])}<span style="color:#8fb487;margin-left:18px">{ci + 1}/{n}</span></div>')
        js.append(f'tl.fromTo("#{co}", {{ opacity: 0, y: -14 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, ({t_last}) + 0.35);')
        # the merge
        if end and e.get("merge_at"):
            t_m = self.when(e["merge_at"])
            ML = 600
            svg.append(f'<path id="{gid}-merge" d="M{bx1} {BY} C{mx - 60} {BY} {mx - 40} {MY} {mx} {MY}" fill="none" stroke="{teal}" stroke-width="7" '
                       f'stroke-dasharray="{ML}" stroke-dashoffset="{ML}"/>')
            js.append(f'tl.to("#{co}", {{ opacity: 0, duration: 0.25 }}, ({t_m}) - 0.1);')
            js.append(f'tl.to("#{gid}-ghost", {{ opacity: 0, duration: 0.3 }}, {t_m});')
            js.append(f'tl.fromTo("#{gid}-merge", {{ strokeDashoffset: {ML} }}, {{ strokeDashoffset: 0, duration: 0.8, ease: "power2.inOut" }}, {t_m});')
            js.append(f'tl.fromTo("#{gid}-st{num}", {{ opacity: 0, attr: {{ r: 3 }} }}, {{ opacity: 1, attr: {{ r: 18 }}, duration: 0.4, ease: "back.out(2.5)" }}, ({t_m}) + 0.75);')
            ml = f"{gid}-ml"
            html_.append(f'<div id="{ml}" class="abs" style="left:{mx - 640}px;top:{MY - 70}px;width:600px;text-align:right;font:600 24px/1.3 var(--mono);'
                         f'font-variant-ligatures:none;color:{teal};opacity:0">{_html.escape(e.get("merge_hash", ""))} Merge {_html.escape(e["branch"])}</div>')
            js.append(f'tl.fromTo("#{ml}", {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.4 }}, ({t_m}) + 0.9);')
            for k, (lab, col, dy) in enumerate((("main", ink, 66), ("HEAD", red, 122))):
                pid = f"{gid}-mp{k}"
                html_.append(f'<div id="{pid}" class="abs" style="left:{mx - 46}px;top:{MY + dy}px;height:44px;padding:0 18px;border-radius:22px;border:3px solid {col};'
                             f'color:{col};background:#f1ece2;display:flex;align-items:center;font:700 22px/1 var(--mono);opacity:0">{lab}</div>')
                js.append(f'tl.fromTo("#{pid}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.2)" }}, ({t_m}) + {1.0 + 0.12 * k:.2f});')
            js.append(f'tl.to("#{hp}", {{ opacity: 0, duration: 0.3 }}, ({t_m}) + 0.9);')
            if e.get("next_at"):
                nx = f"{gid}-nx"
                html_.append(f'<div id="{nx}" class="abs" style="left:1660px;top:{MY - 150}px;font:600 26px/1.2 var(--mono);color:{TONE["tag"]};opacity:0">next: {num + 1:02d} →</div>')
                js.append(f'tl.fromTo("#{nx}", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.4 }}, {self.when(e["next_at"])});')
                js.append(f'tl.fromTo("#{gid}-st{num + 1}", {{ attr: {{ r: 16 }} }}, {{ attr: {{ r: 22 }}, duration: 0.3, yoyo: true, repeat: 1 }}, {self.when(e["next_at"])});')
        self.html.append(f'<div id="{gid}" class="abs" style="left:0;top:0;width:{W}px;height:{H}px"><svg class="abs" style="left:0;top:0" width="{W}" height="{H}">'
                         f'{"".join(svg)}</svg>{"".join(html_)}</div>')
        self.js += js
        self.shown.append("#" + gid)
        if e.get("out"):
            self.js.append(f'tl.to("#{gid}", {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')

    def el_seriesinit(self, e):
        """The series before (and at) its first commit: a ghost main line with episode stations still to come.
        mode "init": unborn main (HEAD -> main -> nothing). mode "first": the root commit lands, main and HEAD move onto it,
        and episode one's branch sprouts. {"mode", "at", "stations_at", "refs_at", "root_at", "root_hash", "root_msg",
        "move_at", "next_at", "next_branch", "episodes": [[num, name, tone], ...], "y"}"""
        gid = self.nid()
        W, H = self.W, self.H
        MY = e.get("y", 700)
        rx = 230
        eps = e["episodes"]
        n = len(eps)
        sx = [470 + (1730 - 470) * k / (n - 1) for k in range(n)]
        first = e.get("mode") == "first"
        ink, muted, red = INK, MUTED, TONE["commit"]
        t_at = self.when(e.get("at"))
        t_st = self.when(e.get("stations_at", e.get("at")))
        svg, html_, js = [], [], []
        # the ghost main line: history not written yet
        L = 1600
        svg.append(f'<line id="{gid}-ghost" x1="{rx}" y1="{MY}" x2="1820" y2="{MY}" stroke="{muted}" stroke-width="5" stroke-dasharray="4 16" '
                   f'stroke-linecap="round" opacity="0"/>')
        js.append(f'tl.fromTo("#{gid}-ghost", {{ opacity: 0 }}, {{ opacity: 0.7, duration: 0.6 }}, {t_at});')
        for k, (num, name, tone) in enumerate(eps):
            sid = f"{gid}-s{k}"
            col = TONE.get(tone, muted)
            svg.append(f'<circle id="{sid}" cx="{sx[k]:.0f}" cy="{MY}" r="15" fill="#e5dfd2" stroke="{col}" stroke-width="4" stroke-dasharray="5 5" opacity="0"/>')
            html_.append(f'<div id="{sid}-l" class="abs" style="left:{sx[k] - 70:.0f}px;top:{MY + 30}px;width:140px;text-align:center;opacity:0">'
                         f'<div style="font:700 24px/1 var(--mono);color:{col}">{num}</div>'
                         f'<div style="margin-top:8px;font:500 19px/1.15 var(--sans);color:{muted}">{_html.escape(name)}</div></div>')
            js.append(f'tl.fromTo(["#{sid}", "#{sid}-l"], {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, ({t_st}) + {0.09 * k:.2f});')
        # the root slot: empty in "init", a real commit in "first"
        slot = f"{gid}-slot"
        svg.append(f'<circle id="{slot}" cx="{rx}" cy="{MY}" r="24" fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="6 7" opacity="0"/>')
        js.append(f'tl.fromTo("#{slot}", {{ opacity: 0 }}, {{ opacity: 0.8, duration: 0.4 }}, {t_at});')
        if not first:
            nc = f"{gid}-nc"
            html_.append(f'<div id="{nc}" class="abs" style="left:{rx - 120}px;top:{MY - 84}px;width:240px;text-align:center;font:600 22px/1 var(--mono);'
                         f'color:{muted};opacity:0">no commits yet</div>')
            js.append(f'tl.fromTo("#{nc}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, ({t_at}) + 0.3);')
        # refs: HEAD -> main, which points at the root slot (dashed: the branch does not exist yet)
        t_rf = self.when(e.get("refs_at", e.get("at")))
        pills = []
        for k, (lab, col) in enumerate((("main", ink), ("HEAD", red))):
            pid = f"{gid}-p{k}"
            pills.append(pid)
            html_.append(f'<div id="{pid}" class="abs" style="left:{rx - 46}px;top:{MY + 50 + 66 * k}px;height:50px;padding:0 20px;border-radius:25px;'
                         f'border:4px dashed {col};color:{col};background:#f1ece2;display:flex;align-items:center;font:700 26px/1 var(--mono);opacity:0">{lab}</div>')
            js.append(f'tl.fromTo("#{pid}", {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "back.out(1.8)" }}, ({t_rf}) + {0.25 * (1 - k):.2f});')
        if first:
            t_r = self.when(e["root_at"])
            root = f"{gid}-root"
            svg.append(f'<g id="{gid}-under"></g>')
            svg.append(f'<circle id="{root}" cx="{rx}" cy="{MY}" r="22" fill="{ink}" stroke="{ink}" stroke-width="3" opacity="0"/>')
            js.append(f'tl.to("#{slot}", {{ opacity: 0, duration: 0.2 }}, {t_r});')
            js.append(f'tl.fromTo("#{root}", {{ opacity: 0, attr: {{ r: 3 }} }}, {{ opacity: 1, attr: {{ r: 22 }}, duration: 0.45, ease: "back.out(2.5)" }}, {t_r});')
            co = f"{gid}-co"
            html_.append(f'<div id="{co}" class="abs" style="left:{rx - 40}px;top:{MY - 140}px;padding:14px 22px;border-radius:14px;background:{ink};color:#f1ece2;'
                         f'font:600 30px/1.2 var(--mono);font-variant-ligatures:none;white-space:nowrap;box-shadow:0 16px 36px rgba(0,0,0,.18);opacity:0">'
                         f'<span style="color:#e0a93a">{_html.escape(e["root_hash"])}</span> {_html.escape(e["root_msg"])}</div>')
            js.append(f'tl.fromTo("#{co}", {{ opacity: 0, y: -14 }}, {{ opacity: 1, y: 0, duration: 0.35 }}, ({t_r}) + 0.3);')
            t_mv = self.when(e.get("move_at", e["root_at"]))
            js.append(f'tl.set({json.dumps(["#" + p for p in pills])}, {{ borderStyle: "solid" }}, {t_mv});')
            js.append(f'tl.fromTo({json.dumps(["#" + p for p in pills])}, {{ scale: 1 }}, {{ scale: 1.12, duration: 0.18, yoyo: true, repeat: 1, stagger: 0.1 }}, {t_mv});')
            if e.get("next_at"):
                t_n = self.when(e["next_at"])
                js.append(f'tl.to("#{co}", {{ opacity: 0, y: -10, duration: 0.3 }}, ({t_n}) - 0.1);')  # make room for the branch
                bcol = TONE.get(eps[0][2], muted)
                BY, bx = MY - 260, sx[0] - 40
                BL = 700
                svg.insert(svg.index(f'<g id="{gid}-under"></g>'), f'<path id="{gid}-br" d="M{rx} {MY} C{rx + 150} {MY} {rx + 90} {BY} {bx} {BY}" fill="none" stroke="{bcol}" stroke-width="7" '
                           f'stroke-dasharray="{BL}" stroke-dashoffset="{BL}"/>')
                js.append(f'tl.fromTo("#{gid}-br", {{ strokeDashoffset: {BL} }}, {{ strokeDashoffset: 0, duration: 0.8, ease: "power2.inOut" }}, {t_n});')
                svg.append(f'<circle id="{gid}-b0" cx="{bx}" cy="{BY}" r="13" fill="{bcol}" opacity="0"/>')
                js.append(f'tl.fromTo("#{gid}-b0", {{ opacity: 0, attr: {{ r: 2 }} }}, {{ opacity: 1, attr: {{ r: 13 }}, duration: 0.3, ease: "back.out(2.5)" }}, ({t_n}) + 0.75);')
                bp = f"{gid}-bp"
                html_.append(f'<div id="{bp}" class="abs" style="left:{bx + 40}px;top:{BY - 38}px;height:76px;border-radius:38px;padding:0 30px;border:5px solid {bcol};'
                             f'color:{bcol};background:#f1ece2;display:flex;align-items:center;font:700 40px/1 var(--mono);white-space:nowrap;opacity:0">'
                             f'{_html.escape(e.get("next_branch", "ep/01"))}</div>')
                js.append(f'tl.fromTo("#{bp}", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: "back.out(1.8)" }}, ({t_n}) + 0.9);')
                nx = f"{gid}-nx"
                html_.append(f'<div id="{nx}" class="abs" style="left:{bx + 50}px;top:{BY + 56}px;font:600 28px/1.2 var(--mono);color:{bcol};opacity:0">next: {eps[0][0]} →</div>')
                js.append(f'tl.fromTo("#{nx}", {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.4 }}, ({t_n}) + 1.2);')
                js.append(f'tl.fromTo("#{gid}-s0", {{ attr: {{ r: 15 }} }}, {{ attr: {{ r: 21 }}, duration: 0.3, yoyo: true, repeat: 1 }}, ({t_n}) + 1.2);')
        self.html.append(f'<div id="{gid}" class="abs" style="left:0;top:0;width:{W}px;height:{H}px"><svg class="abs" style="left:0;top:0" width="{W}" height="{H}">'
                         f'{"".join(svg)}</svg>{"".join(html_)}</div>')
        self.js += js
        self.shown.append("#" + gid)
        if e.get("out"):
            self.js.append(f'tl.to("#{gid}", {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')

    # ---- episode 05: diffs
    def el_editgraph(self, e):
        """Myers' edit graph: A along the top (x), B down the side (y). Right = delete, down = insert, diagonal = a match (free).
        {"x","y","cell","a": "ABCABBA","b": "CBABAC","at","diag_at": cue,
         "fronts": [{"pts": [[x, y], ...], "label": "D=1", "at"}],   furthest-reaching points per number of edits
         "path": [[x, y], ...], "path_at": cue, "path_dur": 2.4}   the final path; diagonal steps green, edits red/teal"""
        gid = self.nid()
        x0, y0, c = e["x"], e["y"], e.get("cell", 90)
        A, B = e["a"], e["b"]
        n, m = len(A), len(B)
        svg, html_, js = [], [], []
        t0 = self.when(e.get("at"))
        P = lambda gx, gy: (x0 + gx * c, y0 + gy * c)
        for gx in range(n + 1):
            (ax, ay), (bx, by) = P(gx, 0), P(gx, m)
            svg.append(f'<line class="{gid}-g" x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{LINE}" stroke-width="3" opacity="0"/>')
        for gy in range(m + 1):
            (ax, ay), (bx, by) = P(0, gy), P(n, gy)
            svg.append(f'<line class="{gid}-g" x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{LINE}" stroke-width="3" opacity="0"/>')
        js.append(f'tl.fromTo(".{gid}-g", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, stagger: 0.02 }}, {t0});')
        for gx in range(n):
            for gy in range(m):
                if A[gx] == B[gy]:
                    (ax, ay), (bx, by) = P(gx, gy), P(gx + 1, gy + 1)
                    svg.append(f'<line class="{gid}-dg" x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{TONE["green"]}" stroke-width="3" '
                               f'stroke-dasharray="6 8" opacity="0"/>')
        if e.get("diag_at"):
            js.append(f'tl.fromTo(".{gid}-dg", {{ opacity: 0 }}, {{ opacity: 0.8, duration: 0.4, stagger: 0.04 }}, {self.when(e["diag_at"])});')
        fs = e.get("letter_size", 34)
        for k, ch in enumerate(A):
            px, py = P(k + 0.5, 0)
            html_.append(f'<div class="abs {gid}-la" style="left:{px - 30:.0f}px;top:{py - 62:.0f}px;width:60px;text-align:center;font:700 {fs}px/1 var(--mono);color:{TONE["commit"]};opacity:0">{esc(ch)}</div>')
        for k, ch in enumerate(B):
            px, py = P(0, k + 0.5)
            html_.append(f'<div class="abs {gid}-lb" style="left:{px - 66:.0f}px;top:{py - fs * 0.55:.0f}px;width:44px;text-align:center;font:700 {fs}px/1 var(--mono);color:{TONE["tree"]};opacity:0">{esc(ch)}</div>')
        js.append(f'tl.fromTo(".{gid}-la", {{ opacity: 0, y: -14 }}, {{ opacity: 1, y: 0, duration: 0.35, stagger: 0.05 }}, ({t0}) + 0.2);')
        js.append(f'tl.fromTo(".{gid}-lb", {{ opacity: 0, x: -14 }}, {{ opacity: 1, x: 0, duration: 0.35, stagger: 0.05 }}, ({t0}) + 0.35);')
        for lab, lx, ly in ((e.get("a_label", "OLD (A) →"), x0, y0 - 116), (e.get("b_label", "NEW (B) ↓"), x0 - 250, y0 + m * c / 2 - 14)):
            html_.append(f'<div class="abs lbl {gid}-ll" style="left:{lx}px;top:{ly}px;opacity:0">{esc(lab)}</div>')
        js.append(f'tl.fromTo(".{gid}-ll", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, ({t0}) + 0.3);')
        # frontiers: one ring of points per number of edits d
        for fi, f in enumerate(e.get("fronts", [])):
            tone = f.get("tone", "blob")
            tf = self.when(f["at"])
            for (gx, gy) in f["pts"]:
                if gx > n or gy > m:
                    continue
                px, py = P(gx, gy)
                svg.append(f'<circle class="{gid}-f{fi}" cx="{px}" cy="{py}" r="13" fill="{FILL[tone].replace("0.1", "0.5")}" stroke="{TONE[tone]}" stroke-width="4" opacity="0"/>')
            if f.get("label"):
                lx, ly = f.get("label_xy", P(*max(f["pts"], key=lambda q: q[0] - q[1])))
                html_.append(f'<div class="abs {gid}-f{fi}" style="left:{lx + 16:.0f}px;top:{ly + 10:.0f}px;font:700 24px/1 var(--mono);color:{TONE[tone]};opacity:0;white-space:nowrap">{esc(f["label"])}</div>')
            js.append(f'tl.fromTo(".{gid}-f{fi}", {{ opacity: 0, scale: 0.3, transformOrigin: "50% 50%", transformBox: "fill-box" }}, '
                      f'{{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)", stagger: 0.06 }}, {tf});')
            if f.get("dim", True) and fi + 1 < len(e.get("fronts", [])):
                js.append(f'tl.to(".{gid}-f{fi}", {{ opacity: 0.35, duration: 0.3 }}, {self.when(e["fronts"][fi + 1]["at"])});')
        if e.get("path"):
            pts = e["path"]
            tp = self.when(e["path_at"])
            dur = e.get("path_dur", 2.4)
            step = dur / max(1, len(pts) - 1)
            for k, ((ax_, ay_), (bx_, by_)) in enumerate(zip(pts, pts[1:])):
                (ax, ay), (bx, by) = P(ax_, ay_), P(bx_, by_)
                diag = bx_ > ax_ and by_ > ay_
                col = TONE["green"] if diag else (TONE["red"] if bx_ > ax_ else TONE["ref"])
                L = math.hypot(bx - ax, by - ay)
                pid = f"{gid}-p{k}"
                svg.append(f'<line id="{pid}" x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{col}" stroke-width="10" stroke-linecap="round" '
                           f'stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" opacity="0"/>')
                js.append(f'tl.set("#{pid}", {{ opacity: 1 }}, ({tp}) + {k * step:.2f});')
                js.append(f'tl.fromTo("#{pid}", {{ strokeDashoffset: {L:.0f} }}, {{ strokeDashoffset: 0, duration: {step:.2f}, ease: "none" }}, ({tp}) + {k * step:.2f});')
        self.html.append(f'<div id="{gid}" class="abs" data-layout-ignore style="left:0;top:0;width:{self.W}px;height:{self.H}px">'
                         f'<svg class="abs" style="left:0;top:0;overflow:visible" width="{self.W}" height="{self.H}">{"".join(svg)}</svg>{"".join(html_)}</div>')
        self.js += js
        self.shown.append("#" + gid)
        if e.get("out"):
            self.js.append(f'tl.to("#{gid}", {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')

    def el_linelinks(self, e):
        """Two listings side by side with curves joining matched lines (anchors).
        {"x","y","w": 640,"gap": 260,"size": 18,"left": [lines],"right": [lines],"titles": ["old","new"],"at",
         "links": [{"pairs": [[i, j], ...] (1-based), "tone": "tree", "at"}], "marks": [{"side": "left"|"right", "lines": [k], "tone", "at"}]}"""
        gid = self.nid()
        x0, y0, w, gap = e["x"], e["y"], e.get("w", 640), e.get("gap", 260)
        size = e.get("size", 18)
        lh = round(size * e.get("lh", 1.45))
        t0 = self.when(e.get("at"))
        svg, html_, js = [], [], []
        cols = [(x0, e["left"]), (x0 + w + gap, e["right"])]
        for ci, (cx, lines) in enumerate(cols):
            ttl = e.get("titles", ["old", "new"])[ci]
            html_.append(f'<div class="abs lbl {gid}-t" style="left:{cx}px;top:{y0 - 44}px;opacity:0">{esc(ttl)}</div>')
            for k, ln in enumerate(lines):
                html_.append(f'<div id="{gid}-{ci}-{k + 1}" class="abs {gid}-c{ci}" style="left:{cx}px;top:{y0 + k * lh}px;width:{w}px;height:{lh}px;padding-left:12px;'
                             f'border-radius:6px;white-space:pre;overflow:hidden;font:500 {size}px/{lh}px var(--mono);color:{INK};opacity:0">'
                             f'<span style="color:{MUTED};display:inline-block;width:{size * 2}px">{k + 1}</span>{esc(ln) or " "}</div>')
            js.append(f'tl.fromTo(".{gid}-c{ci}", {{ opacity: 0, x: {-20 if ci == 0 else 20} }}, {{ opacity: 1, x: 0, duration: 0.3, stagger: 0.02 }}, ({t0}) + {0.15 * ci});')
        js.append(f'tl.fromTo(".{gid}-t", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t0});')
        for mi, mk in enumerate(e.get("marks", [])):
            ci = 0 if mk.get("side", "left") == "left" else 1
            tone = mk.get("tone", "blob")
            sel = ", ".join(f"#{gid}-{ci}-{k}" for k in mk["lines"])
            js.append(f'tl.to("{sel}", {{ backgroundColor: "{FILL[tone].replace("0.1", "0.3")}", color: "{TONE[tone]}", duration: 0.3, stagger: 0.03 }}, {self.when(mk["at"])});')
            if mk.get("out"):
                js.append(f'tl.to("{sel}", {{ backgroundColor: "rgba(0,0,0,0)", color: "{INK}", duration: 0.3 }}, {self.when(mk["out"])});')
        for li, lk in enumerate(e.get("links", [])):
            tone = lk.get("tone", "tree")
            tl_ = self.when(lk["at"])
            for k, (i, j) in enumerate(lk["pairs"]):
                ax, ay = x0 + w + 8, y0 + (i - 0.5) * lh
                bx, by = x0 + w + gap - 8, y0 + (j - 0.5) * lh
                mx = (ax + bx) / 2
                d = f"M{ax:.0f} {ay:.0f} C{mx:.0f} {ay:.0f} {mx:.0f} {by:.0f} {bx:.0f} {by:.0f}"
                L = math.hypot(bx - ax, by - ay) * 1.2 + 20
                pid = f"{gid}-l{li}-{k}"
                svg.append(f'<path id="{pid}" class="{gid}-L{li}" d="{d}" stroke="{TONE[tone]}" stroke-width="{lk.get("stroke", 4)}" fill="none" stroke-linecap="round" '
                           f'stroke-dasharray="{L:.0f}" stroke-dashoffset="{L:.0f}" opacity="0"/>')
                js.append(f'tl.set("#{pid}", {{ opacity: {lk.get("opacity", 0.85)} }}, ({tl_}) + {0.12 * k:.2f});')
                js.append(f'tl.fromTo("#{pid}", {{ strokeDashoffset: {L:.0f} }}, {{ strokeDashoffset: 0, duration: 0.5, ease: "power2.inOut" }}, ({tl_}) + {0.12 * k:.2f});')
            if lk.get("out"):
                js.append(f'tl.to(".{gid}-L{li}", {{ opacity: 0, duration: 0.3 }}, {self.when(lk["out"])});')
        self.html.append(f'<div id="{gid}" class="abs" data-layout-ignore style="left:0;top:0;width:{self.W}px;height:{self.H}px">'
                         f'<svg class="abs" style="left:0;top:0" width="{self.W}" height="{self.H}">{"".join(svg)}</svg>{"".join(html_)}</div>')
        self.js += js
        self.shown.append("#" + gid)
        if e.get("out"):
            self.js.append(f'tl.to("#{gid}", {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')

    for name, fn in list(locals().items()):
        if name.startswith("el_"):
            setattr(Scene, name, fn)
