"""Scene specs: scenes/<id>.json -> the HTML fragment build.py mounts.

A spec is {"els": [element, ...]}. Coordinates are px on the canvas (1920x1080 landscape, 1080x1920 vertical).
Landscape content lives in x 160-1760, y 140-850 (the band below is for subtitles). Vertical: x 70-1010, y 220-1300.
Every element may carry  "at": "spoken words" | ["spoken words", nth] | seconds   (when it appears; checked against the narration),
                         "out": same form (when it disappears), "dim": same form (fade to 25%), "dx"/"dy": entrance offset.
Elements: statement, text, chip, strip, box, arrow, flow, cards, list, table, bars, stat, code, media, camera, bgword, clear,
          plus the git elements in tools/gitels.py: hash, object, term, files, dag, marker.
Tones: blob tree commit tag ref ink muted green red (legacy: gold mint coral violet sky white).  *word* = serif-italic emphasis.
Any string may hold {{key}}: filled from the episode's facts file (demo/out/*.json) by build.py.

bars:  {"x","y","w","rh","gap","max": 100, "label_w", "rows": [{"label","value","text","tone","at"}]}
stat:  {"x","y","w","value","decimals","prefix","suffix","label","tone","size","at"}   (counts up)
code:  {"x","y","w","h","title","source": "crates/x.rs:10-20","lang": "rust"|"python","size","code": "...",
        "hl": [{"lines": [3, 5], "at": cue, "out": cue, "tone": "gold"}]}          (lines count from 1; light syntax colouring)
media: {"x","y","w","h","src": "assets/media/name.png|.mp4","trim": [start_s, end_s],"fit": "contain"|"cover",
        "placeholder": {"title","shots": ["..."]}}   (until src exists, a labelled slot card stands in; video plays from its "at" cue)
clear: {"at": cue}  fades out every element created before it
"""
import html as _html
import json
import math
import re

# "Plumbing" palette (light, low-glare). Object types own a colour everywhere:
#   blob = amber, tree = teal, commit = vermilion, tag = violet, ref = blue.  Legacy tone names map onto them.
TONE = {"blob": "#8a5a08", "tree": "#11655f", "commit": "#a83a22", "tag": "#6a52b0", "ref": "#2a5e88",
        "ink": "#2e323c", "muted": "#625b4f", "green": "#3f7d3a", "red": "#b3412f", "paper": "#f1ece2", "phosphor": "#7cff9b", "amber2": "#ffb347"}
FILL = {"blob": "rgba(201,138,30,0.13)", "tree": "rgba(31,127,121,0.11)", "commit": "rgba(196,73,46,0.11)",
        "tag": "rgba(106,82,176,0.11)", "ref": "rgba(47,104,150,0.11)", "ink": "rgba(46,50,60,0.05)",
        "muted": "rgba(125,118,104,0.08)", "green": "rgba(63,125,58,0.11)", "red": "rgba(179,65,47,0.11)", "paper": "rgba(241,236,226,0.10)",
        "phosphor": "rgba(124,255,155,0.10)", "amber2": "rgba(255,179,71,0.12)"}
for _old, _new in (("gold", "blob"), ("mint", "tree"), ("coral", "commit"), ("violet", "tag"), ("sky", "ref"), ("white", "ink")):
    TONE[_old], FILL[_old] = TONE[_new], FILL[_new]
INK, MUTED, LINE, PANEL, CODEBG, CODEHEAD = "#2e323c", "#625b4f", "#d3cab8", "#f1ece2", "#f4efe6", "#e9e2d5"


def norm(w):
    return re.sub(r"[^a-z0-9']+", "", w.lower())


RUST_KW = r"\b(fn|let|mut|pub|const|if|else|for|in|while|loop|return|match|impl|struct|enum|use|as|self|Self|u64|u32|i32|f32|usize|bool|true|false)\b"
PY_KW = r"\b(def|class|return|for|in|if|else|elif|import|from|with|as|self|None|True|False|and|or|not|lambda|print)\b"
C_KW = r"\b(int|char|void|unsigned|const|static|struct|return|if|else|for|while|sizeof|size_t)\b"
SH_KW = r"\b(git|echo|printf|cat|ls|cd|find|python3|zlib|sha1sum|shasum|mkdir|tree)\b"
KW = {"python": PY_KW, "rust": RUST_KW, "c": C_KW, "shell": SH_KW}
CM = {"python": "#", "shell": "#", "rust": "//", "c": "//"}


def highlight(line, lang):
    """Escape and colour one line of code on the light panel: comments muted, strings teal, keywords vermilion, numbers amber."""
    if lang == "text":
        return _html.escape(line) or "&nbsp;"
    cm = CM.get(lang, "//")
    code, comment = (line.split(cm, 1) + [None])[:2] if cm in line and not (lang == "shell" and not line.lstrip().startswith("#")) else (line, None)
    out, pos = [], 0
    tok = re.compile(r'("[^"]*"|\'[^\']*\')|' + KW.get(lang, RUST_KW) + r'|(\b\d[\d_.e-]*\b)')
    for m in tok.finditer(code):
        out.append(_html.escape(code[pos:m.start()]))
        col = "#11655f" if m.group(1) else ("#8a5a08" if m.group(m.lastindex) and m.lastindex > 2 else "#a83a22")
        out.append(f'<span style="color:{col}">{_html.escape(m.group(0))}</span>')
        pos = m.end()
    out.append(_html.escape(code[pos:]))
    if comment is not None:
        out.append(f'<span style="color:#9a9282">{_html.escape(cm + comment)}</span>')
    return "".join(out) or "&nbsp;"


class Scene:
    def __init__(self, sid, vo, W, H, tfun=None, ep=None):
        self.sid, self.W, self.H, self.tfun, self.ep = sid, W, H, tfun, ep
        self.words = [norm(w) for w in vo.split()]
        self.n = 0
        self.html, self.js, self.made, self.shown = [], [], [], []

    def nid(self):
        self.n += 1
        i = f"{self.sid}-e{self.n}"
        self.made.append(i)
        return i

    def when(self, at, delay=0.0):
        if at is None:
            return "0.5"
        if isinstance(at, (int, float)):
            return repr(float(at) + delay)
        phrase, nth = (at, 0) if isinstance(at, str) else (at[0], at[1])
        q = [norm(w) for w in phrase.split() if norm(w)]
        hits = [i for i in range(len(self.words) - len(q) + 1) if self.words[i:i + len(q)] == q]
        if len(hits) <= nth:
            raise SystemExit(f"{self.sid}: cue not found in narration: {phrase!r} (occurrence {nth})")
        s = f"at({json.dumps(phrase)}, {nth})"
        return s + (f" + {delay}" if delay else "")

    # Motion vocabulary ("lively" house style, approved 2026-11-13): every entrance has a character, every exit is a
    # depth-of-field step back. Elements pick a default by type; "motion" in a spec overrides it.
    ENTER = {
        "fade": ('{ opacity: 0, x: DX, y: DY }', '{ opacity: 1, x: 0, y: 0, duration: 0.5, ease: "power3.out"ST }'),
        "slam": ('{ opacity: 0, scale: 1.35, rotation: -2 }', '{ opacity: 1, scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.2)"ST }'),
        # rail: mechanical slide along a track, hard stop (the "Plumbing" signature entrance)
        "rail": ('{ opacity: 0, x: 220 }', '{ opacity: 1, x: 0, duration: 0.5, ease: "expo.out"ST }'),
        "snap": ('{ opacity: 0, x: 160 }', '{ opacity: 1, x: 0, duration: 0.45, ease: "power4.out"ST }'),
        "pop": ('{ opacity: 0, scale: 0.4 }', '{ opacity: 1, scale: 1, duration: 0.42, ease: "back.out(2.6)"ST }'),
        "flip": ('{ opacity: 0, rotationX: -70, y: 40, transformPerspective: 1200, transformOrigin: "50% 0%" }',
                 '{ opacity: 1, rotationX: 0, y: 0, duration: 0.6, ease: "back.out(1.4)"ST }'),
        "slide": ('{ opacity: 0, x: -60 }', '{ opacity: 1, x: 0, duration: 0.5, ease: "power3.out"ST }'),
        "rise": ('{ opacity: 0, y: 60, scale: 0.96 }', '{ opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out"ST }'),
        "tilt": ('{ opacity: 0, y: 120, rotationX: 50, scale: 0.8, transformPerspective: 1400 }',
                 '{ opacity: 1, y: 0, rotationX: 0, scale: 1, duration: 0.9, ease: "back.out(1.3)"ST }'),
        # multi-device-splay: start stacked at the centre (DX, DY = offset back to the stack), fan out with a turn
        "splay": ('{ opacity: 0, x: DX, y: DY, rotation: ROT, scale: 0.82 }', '{ opacity: 1, x: 0, y: 0, rotation: 0, scale: 1, duration: 0.9, ease: "power3.out"ST }'),
        # device-frame-stage: the phone swings in from a 3D turn and settles slightly angled
        "device": ('{ opacity: 0, y: 90, rotationY: -38, rotationX: 12, scale: 0.86, transformPerspective: 1600 }',
                   '{ opacity: 1, y: 0, rotationY: -8, rotationX: 4, scale: 1, duration: 1.0, ease: "power3.out"ST }'),
    }

    def reveal(self, sel, e, stagger=None, motion="fade"):
        self.shown.append(sel)
        if e.get("static"):  # visible from frame 0 (a Short's opening card doubles as its first frame)
            self.js.append(f'tl.set("{sel}", {{ opacity: 1 }}, 0);')
            if e.get("out"):
                self.js.append(f'tl.to("{sel}", {{ opacity: 0, duration: 0.35, ease: "power2.in" }}, {self.when(e["out"])});')
            return
        motion = e.get("motion", motion)
        if motion == "words":  # kinetic-center-build: words arrive one by one from the right, out of blur
            t = self.when(e.get("at"), e.get("delay", 0.0))
            self.js.append(f'tl.set("{sel}", {{ opacity: 1 }}, {t});')
            self.js.append(f'tl.fromTo("{sel} .w", {{ opacity: 0, x: 70, filter: "blur(10px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", '
                           f'duration: 0.45, ease: "power3.out", stagger: 0.07 }}, {t});')
            if e.get("mark"):
                self.js.append(f'tl.fromTo("{sel} .mk", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power3.out" }}, ({t}) + 0.5);')
            if e.get("out"):
                self.js.append(f'tl.to("{sel}", {{ opacity: 0, scale: 0.96, filter: "blur(6px)", duration: 0.4, ease: "power2.in" }}, {self.when(e["out"])});')
            return
        fr, to = self.ENTER[motion]
        fr = fr.replace("DX", str(e.get("dx", 0))).replace("DY", str(e.get("dy", 18))).replace("ROT", str(e.get("rot", 0)))
        to = to.replace("ST", f", stagger: {stagger}" if stagger else "")
        t = self.when(e.get("at"), e.get("delay", 0.0))
        self.js.append(f'tl.fromTo("{sel}", {fr}, {to}, {t});')
        if e.get("mark"):  # marker sweep under the element, after it lands
            self.js.append(f'tl.fromTo("{sel} .mk", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.5, ease: "power3.out" }}, ({t}) + 0.35);')
        if e.get("pulse"):  # one emphasis beat
            self.js.append(f'tl.fromTo("{sel}", {{ scale: 1 }}, {{ scale: 1.06, duration: 0.18, ease: "power2.out", yoyo: true, repeat: 1 }}, {self.when(e["pulse"])});')
        if e.get("dim"):
            self.js.append(f'tl.to("{sel}", {{ opacity: {e.get("dim_to", 0.25)}, duration: 0.5 }}, {self.when(e["dim"])});')
        if e.get("out"):
            self.js.append(f'tl.to("{sel}", {{ opacity: 0, scale: 0.96, filter: "blur(6px)", duration: 0.4, ease: "power2.in" }}, {self.when(e["out"])});')

    def fmt(self, s):
        s = _html.escape(s).replace("\n", "<br>")
        return re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)

    def add(self, e):
        getattr(self, "el_" + e["type"])(e)

    # ---- text
    def el_statement(self, e):
        i = self.nid()
        size = e.get("size", 72)
        w = e.get("w", self.W - 320)
        mk = ""
        if e.get("mark"):
            mw = min(w, e.get("mark_w", int(size * 0.5 * len(e["text"].split("\n")[-1].replace("*", "")))))
            ml = (w - mw) // 2 if e.get("align", "center") == "center" else 0
            mk = (f'<div class="mk" style="position:absolute;left:{ml}px;bottom:{-int(size * 0.18)}px;width:{mw}px;height:{max(10, size // 7)}px;'
                  f'border-radius:8px;background:{TONE[e["mark"]]};transform-origin:left center"></div>')
        words = len(e["text"].split())
        body = self.fmt(e["text"])
        if words > 3:  # wrap each word (keeping <em> and <br>) so it can build word by word
            body = re.sub(r"(<em>.*?</em>|<br>|[^\s<]+)", lambda m: m.group(1) if m.group(1) == "<br>" else f'<span class="w" style="display:inline-block">{m.group(1)}</span>', body)
        self.html.append(f'<div id="{i}" class="note d" style="left:{e.get("x", (self.W - w) // 2)}px;top:{e.get("y", 360)}px;width:{w}px;'
                         f'text-align:{e.get("align", "center")};font:{e.get("weight", 700)} {size}px/1.15 var(--sans);letter-spacing:-0.02em;'
                         f'color:{TONE[e.get("color", "white")]}">{body}{mk}</div>')
        self.reveal("#" + i, e, motion=("words" if words > 3 else "slam") if size >= 40 else "rise")

    def el_text(self, e):
        i = self.nid()
        font = "var(--mono)" if e.get("font") == "mono" else "var(--sans)"
        self.html.append(f'<div id="{i}" class="note d" style="left:{e["x"]}px;top:{e["y"]}px;width:{e.get("w", 700)}px;text-align:{e.get("align", "left")};'
                         f'font-family:{font};font-weight:{e.get("weight", 400)};font-size:{e.get("size", 30)}px;color:{TONE[e.get("color", "white")]}">{self.fmt(e["text"])}</div>')
        self.reveal("#" + i, e, motion="rise")

    # ---- chips and boxes
    def chip_html(self, i, x, y, w, h, text, tone, size=28, font="mono", weight=600, extra="", cls=""):
        fam = "var(--mono)" if font == "mono" else "var(--sans)"
        return (f'<div id="{i}" class="chip d {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font:{weight} {size}px/1.15 {fam};'
                f'border-color:{TONE[tone]};background:{FILL[tone]};color:{TONE[tone]};{extra}"><span>{self.fmt(text)}</span></div>')

    def el_chip(self, e):
        i = self.nid()
        self.html.append(self.chip_html(i, e["x"], e["y"], e.get("w", 220), e.get("h", 64), e["text"], e.get("tone", "gold"), e.get("size", 28),
                                        e.get("font", "mono"), extra="text-decoration:line-through;" if e.get("strike") else ""))
        self.reveal("#" + i, e, motion="pop")

    def el_strip(self, e):
        gid = self.nid()
        toks, tones = e["tokens"], e.get("tones", [])
        w, h, gap = e.get("w", 110), e.get("h", 72), e.get("gap", 14)
        cls = gid + "-t"
        for k, tok in enumerate(toks):
            t = tones[k] if k < len(tones) else e.get("tone", "gold")
            self.html.append(self.chip_html(f"{gid}-{k}", e["x"] + k * (w + gap), e["y"], w, h, tok, t, e.get("size", 28), cls=cls))
        if e.get("label"):
            li = self.nid()
            self.html.append(f'<div id="{li}" class="lbl d" style="left:{e["x"]}px;top:{e["y"] - 40}px">{_html.escape(e["label"])}</div>')
            self.reveal("#" + li, e)
        self.reveal("." + cls, e, stagger=e.get("stagger", 0.08), motion="pop")

    def el_box(self, e):
        i = self.nid()
        t = e.get("tone", "gold")
        ts, ss = e.get("title_size", 32), e.get("sub_size", 26)
        sub = (f'<div class="abs" style="left:26px;top:{26 + ts + 14}px;width:{e["w"] - 52}px;font:400 {ss}px/1.35 var(--sans);color:#4a4e58">'
               f'{self.fmt(e["sub"])}</div>') if e.get("sub") else ""
        self.html.append(f'<div id="{i}" class="panel d" style="left:{e["x"]}px;top:{e["y"]}px;width:{e["w"]}px;height:{e["h"]}px;border-color:{TONE[t]};background:{FILL[t]}">'
                         f'<div class="abs" style="left:26px;top:22px;width:{e["w"] - 52}px;font:700 {ts}px/1.1 var(--mono);color:{TONE[t]}">{self.fmt(e["title"])}</div>{sub}</div>')
        self.reveal("#" + i, e, motion="flip")

    def el_arrow(self, e):
        i = self.nid()
        x1, y1, x2, y2 = e["x1"], e["y1"], e["x2"], e["y2"]
        t = TONE[e.get("tone", "muted")]
        L = math.hypot(x2 - x1, y2 - y1)
        a = math.atan2(y2 - y1, x2 - x1)
        h0 = (x2 - 18 * math.cos(a - 0.45), y2 - 18 * math.sin(a - 0.45))
        h2 = (x2 - 18 * math.cos(a + 0.45), y2 - 18 * math.sin(a + 0.45))
        d = f"M{x1} {y1} L{x2} {y2}" + (f" M{h0[0]:.1f} {h0[1]:.1f} L{x2} {y2} L{h2[0]:.1f} {h2[1]:.1f}" if e.get("head", True) else "")
        lab = ""
        if e.get("label"):
            lab = (f'<div class="lbl" style="left:{(x1 + x2) / 2 - 160:.0f}px;top:{(y1 + y2) / 2 - 40:.0f}px;width:320px;text-align:center;'
                   f'font-size:22px;color:{t}">{_html.escape(e["label"])}</div>')
        self.html.append(f'<div id="{i}" class="abs d" style="left:0;top:0;width:{self.W}px;height:{self.H}px"><svg width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}">'
                         f'<path id="{i}-p" d="{d}" stroke="{t}" stroke-width="3" stroke-linecap="round" fill="none" stroke-dasharray="{L + 60:.0f}" stroke-dashoffset="{L + 60:.0f}"/></svg>{lab}</div>')
        tw = self.when(e.get("at"), e.get("delay", 0.0))
        self.shown.append("#" + i)
        # (arrow) "head": false draws a plain line
        self.js.append(f'tl.fromTo("#{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.2 }}, {tw});')
        self.js.append(f'tl.fromTo("#{i}-p", {{ strokeDashoffset: {L + 60:.0f} }}, {{ strokeDashoffset: 0, duration: 0.6, ease: "power2.inOut" }}, {tw});')
        if e.get("out"):
            self.js.append(f'tl.to("#{i}", {{ opacity: 0, duration: 0.4 }}, {self.when(e["out"])});')

    def el_flow(self, e):
        n = len(e["items"])
        g = e.get("gap", 70)
        W = e.get("w", 1600)
        bw = (W - g * (n - 1)) / n
        h = e.get("h", 150)
        for k, it in enumerate(e["items"]):
            x = e.get("x", 160) + k * (bw + g)
            box = dict(it, type="box", x=round(x), y=e["y"], w=round(bw), h=h)
            for key in ("title_size", "sub_size", "out"):
                if key in e:
                    box.setdefault(key, e[key])
            self.el_box(box)
            if k:
                self.el_arrow({"x1": round(x - g + 10), "y1": e["y"] + h // 2, "x2": round(x - 8), "y2": e["y"] + h // 2,
                               "tone": "muted", "at": it.get("at"), "out": e.get("out")})

    def el_cards(self, e):
        cols, g = e.get("cols", 3), e.get("gap", 30)
        W = e.get("w", 1600)
        cw = (W - g * (cols - 1)) / cols
        for k, it in enumerate(e["items"]):
            r, c = divmod(k, cols)
            card = dict(it, type="box", x=round(e.get("x", 160) + c * (cw + g)), y=e["y"] + r * (e["h"] + g), w=round(cw), h=e["h"])
            card["sub"] = "\n".join(it["lines"]) if it.get("lines") else it.get("sub")
            for key in ("title_size", "sub_size", "out"):
                if key in e:
                    card.setdefault(key, e[key])
            self.el_box(card)

    def el_list(self, e):
        y = e["y"]
        size = e.get("size", 34)
        for it in e["items"]:
            i = self.nid()
            t = it.get("tone", e.get("tone", "gold"))
            self.html.append(f'<div id="{i}" class="note d" style="left:{e["x"]}px;top:{y}px;width:{e.get("w", 1500)}px;font-size:{size}px">'
                             f'<span style="color:{TONE[t]};font-family:var(--mono);margin-right:18px">{it.get("mark", "●")}</span>{self.fmt(it["text"])}</div>')
            self.reveal("#" + i, {k: v for k, v in dict(it, out=it.get("out", e.get("out"))).items() if k != "mark"}, motion="slide")  # list "mark" is the bullet glyph
            y += e.get("gap", size + 30)

    def el_table(self, e):
        gid = self.nid()
        cols = e["cols"]
        x0, y0, rh = e.get("x", 160), e["y"], e.get("rh", 66)
        W = sum(cols)
        fs = e.get("size", 28)

        def row(rid, cells, y, bold=False):
            cx, cs = 0, ""
            for k, (c, w) in enumerate(zip(cells, cols)):
                al = "right" if k >= e.get("right_from", 99) else "left"
                cs += (f'<div class="abs" style="left:{cx + 18}px;top:0;width:{w - 36}px;height:{rh}px;text-align:{al};'
                       f'font:{700 if bold else 500} {fs}px/{rh}px var(--mono)">{self.fmt(str(c))}</div>')
                cx += w
            return (f'<div id="{rid}" class="abs d" style="left:{x0}px;top:{y}px;width:{W}px;height:{rh}px;border:2px solid {"#d3cab8" if not bold else "#b9ae98"};'
                    f'border-radius:12px;background:#f1ece2;color:{TONE["white"] if not bold else TONE["muted"]}">{cs}</div>')

        if e.get("header"):
            hid = f"{gid}-h"
            self.html.append(row(hid, e["header"], y0, bold=True))
            self.reveal("#" + hid, {"at": e.get("header_at", e.get("at")), "out": e.get("out")}, motion="rise")
            y0 += rh + 10
        for k, r in enumerate(e["rows"]):
            rid = f"{gid}-r{k}"
            self.html.append(row(rid, r["cells"], y0 + k * (rh + 10)))
            self.reveal("#" + rid, {"at": r.get("at", e.get("at")), "dy": 10, "delay": r.get("delay", 0.06 * k if "at" not in r else 0.0), "out": e.get("out")}, motion="slide")
            for hl in r.get("hl", []):
                self.js.append(f'tl.to("#{rid}", {{ borderColor: "{TONE[hl["tone"]]}", backgroundColor: "{FILL[hl["tone"]]}", duration: 0.4 }}, {self.when(hl["at"])});')
                self.js.append(f'tl.fromTo("#{rid}", {{ scale: 1 }}, {{ scale: 1.03, duration: 0.16, ease: "power2.out", yoyo: true, repeat: 1 }}, {self.when(hl["at"])});')

    # ---- data
    def el_bars(self, e):
        x, y, w = e["x"], e["y"], e["w"]
        rh, gap, lw = e.get("rh", 58), e.get("gap", 26), e.get("label_w", 420)
        mx = e.get("max", 100)
        tw = w - lw - 180
        for k, r in enumerate(e["rows"]):
            i = self.nid()
            t = r.get("tone", "gold")
            yy = y + k * (rh + gap)
            frac = max(0.0, min(1.0, r["value"] / mx))
            self.html.append(
                f'<div id="{i}" class="abs d" style="left:{x}px;top:{yy}px;width:{w}px;height:{rh}px">'
                f'<div class="abs" style="left:0;top:0;width:{lw - 24}px;height:{rh}px;display:flex;align-items:center;justify-content:flex-end;text-align:right;'
                f'font:500 {e.get("size", 28)}px/1.1 var(--mono);color:{TONE["white"]}">{self.fmt(r["label"])}</div>'
                f'<div class="bar-track" style="left:{lw}px;top:0;width:{tw}px;height:{rh}px">'
                f'<div id="{i}-f" class="bar-fill" style="width:{tw * frac:.0f}px;background:{TONE[t]}"></div></div>'
                f'<div id="{i}-v" class="abs" style="left:{lw + tw * frac + 20:.0f}px;top:0;height:{rh}px;display:flex;align-items:center;'
                f'font:700 {e.get("size", 28) + 4}px/1 var(--mono);color:{TONE[t]};white-space:nowrap">{self.fmt(r.get("text", str(r["value"]) + "%"))}</div></div>')
            at = r.get("at", e.get("at"))
            t0 = self.when(at, r.get("delay", 0.12 * k if "at" not in r else 0.0))
            self.shown.append("#" + i)
            self.js.append(f'tl.fromTo("#{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, {t0});')
            self.js.append(f'tl.fromTo("#{i}-f", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 1.0, ease: "back.out(1.2)" }}, {t0});')
            self.js.append(f'tl.fromTo("#{i}-v", {{ opacity: 0, x: -12 }}, {{ opacity: 1, x: 0, duration: 0.4 }}, ({t0}) + 0.5);')
            if "text" not in r and isinstance(r["value"], (int, float)) and r["value"] > 0:  # the value counts up as the bar grows
                dec = 0 if float(r["value"]).is_integer() else 1
                self.js.append(f'(() => {{ const p = {{ v: 0 }}; tl.to(p, {{ v: {r["value"]}, duration: 1.0, ease: "power3.out", onUpdate: () => {{ '
                               f'document.getElementById("{i}-v").textContent = p.v.toFixed({dec}) + "%"; }} }}, {t0}); }})();')
            for key, js in (("dim", 'tl.to("#{i}", {{ opacity: 0.3, duration: 0.5 }}, {t});'), ("out", 'tl.to("#{i}", {{ opacity: 0, duration: 0.4 }}, {t});')):
                v = r.get(key, e.get(key))
                if v:
                    self.js.append(js.format(i=i, t=self.when(v)))

    def el_stat(self, e):
        i = self.nid()
        t = e.get("tone", "gold")
        size = e.get("size", 150)
        dec = e.get("decimals", 0)
        w = e.get("w", 600)
        self.html.append(
            f'<div id="{i}" class="abs d" style="left:{e["x"]}px;top:{e["y"]}px;width:{w}px;text-align:{e.get("align", "center")}">'
            f'<div style="font:700 {size}px/1 var(--sans);letter-spacing:-0.03em;color:{TONE[t]};white-space:nowrap">{_html.escape(e.get("prefix", ""))}'
            f'<span id="{i}-n">{e["value"]:,.{dec}f}</span>{_html.escape(e.get("suffix", ""))}</div>'
            f'<div style="margin-top:18px;font:500 {e.get("label_size", 28)}px/1.3 var(--mono);letter-spacing:0.06em;color:{TONE["muted"]}">{self.fmt(e.get("label", ""))}</div></div>')
        self.reveal("#" + i, e, motion="fade")
        t0s = self.when(e.get("at"), e.get("delay", 0.0))
        self.js.append(f'tl.fromTo("#{i} > div:first-child", {{ scale: 0.5, transformOrigin: "{ {"left": "0% 50%", "right": "100% 50%"}.get(e.get("align", "center"), "50% 50%") }" }}, '
                       f'{{ scale: 1, duration: 1.1, ease: "power3.out" }}, {t0s});')
        if e.get("count", True):
            t0 = self.when(e.get("at"), e.get("delay", 0.0))
            self.js.append(f'tl.fromTo("#{i}-n", {{ innerText: {e.get("from", 0)} }}, {{ innerText: {e["value"]}, duration: {e.get("count_dur", 1.2)}, ease: "power2.out", '
                           f'snap: {{ innerText: {10 ** -dec} }}, modifiers: {{ innerText: (v) => Number(v).toLocaleString("en-US", {{ minimumFractionDigits: {dec}, maximumFractionDigits: {dec} }}) }} }}, {t0});')

    def el_code(self, e):
        i = self.nid()
        x, y, w = e["x"], e["y"], e["w"]
        size = e.get("size", 26)
        lh = round(size * 1.5)
        lines = e["code"].rstrip("\n").split("\n")
        head = 56
        h = e.get("h", head + 24 + lh * len(lines) + 20)
        lang = e.get("lang", "rust")
        parts = [f'<div id="{i}" class="panel d" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#f4efe6;overflow:hidden">',
                 f'<div class="abs" style="left:0;top:0;width:{w}px;height:{head}px;border-bottom:2px solid #d3cab8;background:#e9e2d5"></div>',
                 f'<div class="abs" style="left:22px;top:18px;width:12px;height:12px;border-radius:50%;background:#a83a22"></div>'
                 f'<div class="abs" style="left:42px;top:18px;width:12px;height:12px;border-radius:50%;background:#8a5a08"></div>'
                 f'<div class="abs" style="left:62px;top:18px;width:12px;height:12px;border-radius:50%;background:#11655f"></div>',
                 f'<div class="abs" style="left:96px;top:0;height:{head}px;display:flex;align-items:center;font:500 22px/1 var(--mono);color:#625b4f;white-space:nowrap">'
                 f'{_html.escape(e.get("source", e.get("title", "")))}</div>']
        for k, hl in enumerate(e.get("hl", [])):
            a, b = hl["lines"]
            parts.append(f'<div id="{i}-hl{k}" class="abs" style="left:0;top:{head + 24 + (a - 1) * lh - 4}px;width:{w}px;height:{(b - a + 1) * lh + 8}px;'
                         f'background:{FILL[hl.get("tone", "gold")]};border-left:6px solid {TONE[hl.get("tone", "gold")]};opacity:0"></div>')
        for n, line in enumerate(lines):
            parts.append(f'<div class="abs" style="left:28px;top:{head + 24 + n * lh}px;width:60px;text-align:right;font:400 {size - 4}px/{lh}px var(--mono);color:#625b4f">{n + 1}</div>'
                         f'<div id="{i}-l{n}" class="abs" style="left:110px;top:{head + 24 + n * lh}px;white-space:pre;font:400 {size}px/{lh}px var(--mono);color:#2e323c">{highlight(line, lang)}</div>')
        parts.append("</div>")
        self.html.append("".join(parts))
        self.reveal("#" + i, e, motion="rise")
        if e.get("typing", True):  # type the code in, one line after another, with a caret at the frontier
            t0 = self.when(e.get("at"), e.get("delay", 0.0))
            cps = e.get("cps", 70)
            acc = 0.35
            caret = f'{i}-caret'
            self.html[-1] = self.html[-1].replace("</div>", f'<div id="{caret}" class="abs" style="left:110px;top:{head + 24}px;width:3px;height:{lh - 6}px;background:#11655f;opacity:0"></div></div>', 1) \
                if False else self.html[-1][:-6] + f'<div id="{caret}" class="abs" style="left:110px;top:{head + 27}px;width:3px;height:{lh - 6}px;background:#11655f;opacity:0"></div></div>'
            self.js.append(f'tl.set("#{caret}", {{ opacity: 1 }}, ({t0}) + 0.3);')
            for n, line in enumerate(lines):
                L = max(1, len(line.rstrip()))
                d = round(L / cps, 3)
                cw = size * 0.6
                self.js.append(f'tl.fromTo("#{i}-l{n}", {{ clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: {d}, ease: "steps({L})" }}, ({t0}) + {acc:.2f});')
                self.js.append(f'tl.set("#{caret}", {{ y: {n * lh} }}, ({t0}) + {acc:.2f});')
                self.js.append(f'tl.fromTo("#{caret}", {{ x: 0 }}, {{ x: {L * cw:.0f}, duration: {d}, ease: "steps({L})" }}, ({t0}) + {acc:.2f});')
                acc += d + 0.04
            self.js.append(f'tl.to("#{caret}", {{ opacity: 0, duration: 0.2 }}, ({t0}) + {acc + 0.6:.2f});')
        for k, hl in enumerate(e.get("hl", [])):
            self.js.append(f'tl.fromTo("#{i}-hl{k}", {{ opacity: 0, scaleX: 0, transformOrigin: "0% 50%" }}, {{ opacity: 1, scaleX: 1, duration: 0.4, ease: "power3.out" }}, {self.when(hl["at"])});')
            if hl.get("out"):
                self.js.append(f'tl.to("#{i}-hl{k}", {{ opacity: 0, duration: 0.3 }}, {self.when(hl["out"])});')

    def el_media(self, e):
        import os
        import subprocess
        i = self.nid()
        x, y, w, h = e["x"], e["y"], e["w"], e["h"]
        src = e.get("src", "")
        path = os.path.join(self.ep, src) if self.ep and src else ""
        box = f'left:{x}px;top:{y}px;width:{w}px;height:{h}px'
        if not (path and os.path.exists(path)):
            ph = e.get("placeholder", {})
            shots = "".join(f'<li style="margin-top:10px">{_html.escape(t)}</li>' for t in ph.get("shots", []))
            self.html.append(
                f'<div id="{i}" class="abs d" style="{box};border:3px dashed #b9ae98;border-radius:16px;padding:34px 40px;'
                f'background:repeating-linear-gradient(135deg,#ece6da 0 26px,#e6dfd2 26px 52px)">'
                f'<div style="font:700 22px/1 var(--mono);letter-spacing:0.14em;color:#2a5e88">{_html.escape(ph.get("kind", "SLOT"))} · {_html.escape(src or "assets/media/?")}</div>'
                f'<div style="margin-top:18px;font:700 40px/1.15 var(--sans);color:#2e323c">{_html.escape(ph.get("title", ""))}</div>'
                f'<ul style="margin:14px 0 0 26px;font:400 28px/1.3 var(--sans);color:#5a5e68">{shots}</ul></div>')
            self.reveal("#" + i, e, motion="rise")
            return
        fit = e.get("fit", "contain")
        if src.lower().endswith((".mp4", ".mov", ".webm")):
            full = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode())
            dur = full
            if e.get("trim") or e.get("hold"):
                # trim: [start, end] seconds of the source; hold: seconds to freeze the last frame (so the box never goes blank)
                a, b = e.get("trim", [0, full])
                hold = float(e.get("hold", 0))
                cut = os.path.join(os.path.dirname(src), "_cut", f"{os.path.splitext(os.path.basename(src))[0]}-{a}-{b}-h{hold:g}.mp4")
                cp = os.path.join(self.ep, cut)
                if not os.path.exists(cp) or os.path.getmtime(cp) < os.path.getmtime(path):
                    os.makedirs(os.path.dirname(cp), exist_ok=True)
                    vf = ["-vf", f"tpad=stop_mode=clone:stop_duration={hold}"] if hold else []
                    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a), "-to", str(b), "-i", path, *vf,
                                    "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", cp], check=True)
                src, dur = cut, (b - a) + hold
            at = e.get("at")
            t0 = float(at) if isinstance(at, (int, float)) else (self.tfun(*(at if isinstance(at, list) else [at, 0])) if self.tfun else 0.5)
            self.html.append(f'<div id="{i}" class="abs d" style="{box};border-radius:16px;overflow:hidden;background:#000;border:2px solid #d3cab8">'
                             f'<video id="{i}-v" class="clip" src="{src}" data-start="{t0:.2f}" data-duration="{dur:.2f}" data-track-index="2" muted playsinline '
                             f'style="width:100%;height:100%;object-fit:{fit}"></video></div>')
        elif e.get("device") == "phone":  # device-frame-stage: bezel, island, screen, soft reflection
            r = round(w * 0.14)
            self.html.append(f'<div id="{i}" class="abs d" style="{box};border-radius:{r}px;background:#0a0c0b;padding:{round(w * 0.035)}px;'
                             f'box-shadow:0 0 0 2px #2b3330,0 40px 90px rgba(0,0,0,.6),inset 0 0 0 1px #3a4440">'
                             f'<div style="position:relative;width:100%;height:100%;border-radius:{r - 8}px;overflow:hidden;background:#000">'
                             f'<img src="{src}" alt="" style="width:100%;height:100%;object-fit:cover">'
                             f'<div style="position:absolute;left:50%;top:{round(w * 0.03)}px;width:{round(w * 0.3)}px;height:{round(w * 0.085)}px;margin-left:-{round(w * 0.15)}px;'
                             f'border-radius:99px;background:#000"></div>'
                             f'<div style="position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.10) 0%,rgba(255,255,255,0) 38%)"></div></div></div>')
            self.reveal("#" + i, e, motion=e.get("motion", "device"))
            if e.get("float", True):  # a slow, finite bob so the phone feels held, not pasted
                self.js.append(f'tl.to("#{i}", {{ y: -14, duration: 2.2, ease: "sine.inOut", yoyo: true, repeat: 3 }}, ({self.when(e.get("at"), e.get("delay", 0.0))}) + 1.1);')
            return
        else:
            self.html.append(f'<div id="{i}" class="abs d" style="{box};border-radius:16px;overflow:hidden;background:#000;border:2px solid #d3cab8">'
                             f'<img src="{src}" alt="" style="width:100%;height:100%;object-fit:{fit}"></div>')
        self.reveal("#" + i, e, motion="rise")

    def el_camera(self, e):
        """yt-camera-move: punch the scene camera in (zoom/slide/tilt/pan) at a cue, with an edge-defocus pulse; optional reset."""
        o = {k: e[k] for k in ("zoom", "slideX", "slideY", "tilt", "pan", "roll", "dur") if k in e}
        if "origin" in e:
            o["origin"] = e["origin"]
        self.js.append(f'ytCameraMove(tl, "#{self.sid}-punch", {self.when(e["at"])}, {json.dumps(o)});')
        self.js.append(f'ytDefocusPulse(tl, "#{self.sid}-defocus", {self.when(e["at"])}, {e.get("dur", 1.2)});')
        if e.get("reset"):
            self.js.append(f'ytCameraReset(tl, "#{self.sid}-punch", {self.when(e["reset"])});')

    def el_bgword(self, e):
        """mk-emphasis-type: an oversized, low-contrast word drifting slowly behind the scene."""
        i = self.nid()
        self.html.insert(0, f'<div id="{i}" class="abs" data-layout-ignore style="left:{e.get("x", 80)}px;top:{e.get("y", 260)}px;white-space:nowrap;'
                            f'font:700 {e.get("size", 360)}px/1 var(--sans);letter-spacing:-0.04em;color:rgba(46,50,60,{e.get("alpha", 0.032)});opacity:0">'
                            f'{_html.escape(e["text"])}</div>')
        t = self.when(e.get("at", 0.2))
        self.js.append(f'tl.fromTo("#{i}", {{ opacity: 0, x: 120 }}, {{ opacity: 1, x: 0, duration: 1.2, ease: "power2.out" }}, {t});')
        self.js.append(f'tl.to("#{i}", {{ x: -{e.get("drift", 160)}, duration: DUR, ease: "none" }}, {t});')

    def el_clear(self, e):
        if self.shown:
            self.js.append(f'tl.to({json.dumps(",".join(self.shown))}, {{ opacity: 0, scale: 0.94, filter: "blur(8px)", duration: 0.45, ease: "power2.in" }}, {self.when(e["at"])});')

    def fragment(self):
        return "<style>.d{opacity:0}</style>\n" + "\n".join(self.html) + "\n<script>\n" + "\n".join(self.js) + "\n</script>\n"


import gitels  # noqa: E402
gitels.attach(Scene, TONE, FILL, INK, MUTED, LINE, PANEL, CODEBG, CODEHEAD, highlight)


def fill_facts(x, facts, sid="?"):
    """Replace {{key}} in every string of a spec with the captured demo value; unknown keys stop the build."""
    if isinstance(x, str):
        def sub(m):
            k = m.group(1)
            if k not in facts:
                raise SystemExit(f"{sid}: unknown fact {{{{{k}}}}} (run the demo script, or check the key)")
            return facts[k]
        return re.sub(r"\{\{(\w+)\}\}", sub, x)
    if isinstance(x, list):
        return [fill_facts(v, facts, sid) for v in x]
    if isinstance(x, dict):
        return {k: fill_facts(v, facts, sid) for k, v in x.items()}
    return x


def render(sid, vo, spec, W, H, tfun=None, ep=None, facts=None):
    spec = fill_facts(spec, facts or {}, sid)
    s = Scene(sid, vo, W, H, tfun, ep)
    for e in spec["els"]:
        s.add(e)
    return s.fragment()
