#!/usr/bin/env python3
"""Mockups: the series line as a real git history. Each episode is a branch off main; its chapters are commits; the
episode ends by merging back into main. Builds a real repo (demo/build/series-graph) so every hash and graph is real,
then draws stills in two styles: A (metro line) and B (git log --graph). Output: design/branch-merge/*.png"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "demo"))
from _lib import Repo  # noqa: E402

OUT = ROOT / "design" / "branch-merge"


def chapters(ep):
    s = (ROOT / "episodes" / ep / "SCRIPT.md").read_text()
    return [t for _, t in re.findall(r"^## (\S+) · (?:[^·\n]+ · )?(.+)$", s, re.M)][1:]  # skip the welcome scene


EPS = [("01", "ep/01-objects", "Hashing and objects", "01-objects"), ("02", "ep/02-packfiles", "Packfiles", "02-packfiles"),
       ("03", "ep/03-the-index", "The index", "03-index"), ("04", "ep/04-refs", "Refs, HEAD and the reflog", "04-refs"),
       ("05", "ep/05-diff", "Diff algorithms", "05-diff")]
r = Repo("series-graph", init=False)
facts = {}
# the trailer's intro: a real, empty repository (path shown from the build folder down, as ~/series-graph)
_init = r.git("init", "-b", "main")
facts["init_out"] = _init.replace(str(r.path.parent), "~")
facts["init_head"] = (r.path / ".git" / "HEAD").read_text().rstrip("\n")
facts["init_log"] = r.git("log", ok=True)
facts["init_heads"] = sorted(p.name for p in (r.path / ".git" / "refs" / "heads").iterdir())
r.write("SERIES.md", "# How Git Works\n")
r.commit("How Git Works: the series begins")
facts["main0_hash"] = r.git("rev-parse", "--short", "main")
facts["main0_msg"] = "How Git Works: the series begins"
facts["main0_log"] = r.git("log", "--oneline", "--decorate")
for num, br, title, ep in EPS:
    r.git("switch", "-q", "-c", br)
    for k, ch in enumerate(chapters(ep)):
        r.write(f"{num}.md", f"{k}\n")
        r.commit(ch)
        if num == "03" and k == 0:
            facts["start"] = r.git("log", "--graph", "--oneline", "--decorate", "-n", "9", "--all")
    r.git("switch", "-q", "main")
    r.tick()
    r.git("merge", "-q", "--no-ff", br, "-m", f"Merge {br}: {title}")
    if num == "03":
        facts["end"] = r.git("log", "--graph", "--oneline", "--decorate", "-n", "12")
    facts[f"main{int(num)}"] = r.git("rev-parse", "--short", "main")
    facts[f"c{int(num)}"] = [l.split(" ", 1) for l in r.git("log", "--reverse", "--format=%h %s", "main^1..main^2").splitlines()]
facts["ch3"] = chapters("03-index")
(OUT / "facts.json").write_text(json.dumps(facts, indent=1))

INK, PAPER, MUTED = "#2e323c", "#e5dfd2", "#625b4f"
TONES = {"01": "#8a5a08", "02": "#2a5e88", "03": "#11655f", "04": "#6a52b0"}
CSS = f"""*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1920px;height:1080px;overflow:hidden}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Inter,sans-serif;color:{INK};
background:radial-gradient(circle,rgba(46,50,60,.11) 1.6px,transparent 2.2px) 0 0/36px 36px,radial-gradient(1500px 900px at 35% 30%,#ece6da,rgba(229,223,210,0) 70%),{PAPER}}}
.a{{position:absolute}}.mono{{font-family:'JetBrains Mono',monospace;font-variant-ligatures:none}}
.pill{{position:absolute;height:44px;padding:0 18px;border-radius:22px;border:3px solid;display:flex;align-items:center;font:700 22px/1 'JetBrains Mono',monospace;background:#f1ece2}}
.lbl{{position:absolute;font:600 22px/1.2 'JetBrains Mono',monospace;letter-spacing:.12em;text-transform:uppercase;color:{MUTED}}}"""


def page(body):
    return f"""<!doctype html><html><head><meta charset="UTF-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="1920" data-height="1080">{body}</div>
<script>window.__timelines=window.__timelines||{{}};window.__timelines["main"]=gsap.timeline({{paused:true}});</script></body></html>"""


def header(title, sub):
    return (f'<div class="a mono" style="left:96px;top:56px;display:flex;gap:14px;align-items:center;font:700 22px/1 JetBrains Mono,monospace;letter-spacing:.1em;color:{MUTED}">'
            f'<span style="background:{INK};color:{PAPER};padding:9px 16px;border-radius:19px">EP 03</span>{html.escape(sub)}</div>'
            f'<div class="a" style="left:96px;top:130px;font:800 72px/1.05 Inter,sans-serif;letter-spacing:-.02em">{title}</div>')


# ---- Variant A: metro line, zoomed so the episode's branch spans the gap between station 02 and station 03
MAIN_Y = 800
STX = {0: 190, 1: 360, 2: 1600, 3: 1740}   # 01, 02, 03 (where this branch merges), 04 (next)


def metro(stage, upto=None):
    svg, els = [], []
    teal = TONES["03"]
    svg.append(f'<line x1="110" y1="{MAIN_Y}" x2="1810" y2="{MAIN_Y}" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>')
    svg.append(f'<line x1="1760" y1="{MAIN_Y}" x2="1840" y2="{MAIN_Y}" stroke="{INK}" stroke-width="8" stroke-dasharray="3 14" opacity=".5"/>')
    for k, x in STX.items():
        num = f"{k + 1:02d}"
        col = TONES.get(num, MUTED)
        merged = k < 2 or (k == 2 and stage == "end")
        if k < 2:  # past episodes: a small arc that left main and came back
            svg.append(f'<path d="M{x - 120} {MAIN_Y} C{x - 95} {MAIN_Y - 80} {x - 25} {MAIN_Y - 80} {x} {MAIN_Y}" fill="none" stroke="{col}" stroke-width="5" opacity=".5"/>')
        if merged:
            svg.append(f'<rect x="{x - 16}" y="{MAIN_Y - 16}" width="32" height="32" transform="rotate(45 {x} {MAIN_Y})" fill="{col}" stroke="{INK}" stroke-width="3"/>')
        else:
            svg.append(f'<circle cx="{x}" cy="{MAIN_Y}" r="16" fill="{PAPER}" stroke="{INK if k == 2 else MUTED}" stroke-width="5" opacity="{1 if k == 2 else .5}"/>')
        els.append(f'<div class="a mono" style="left:{x - 60}px;top:{MAIN_Y + 34}px;width:120px;text-align:center;font:700 24px/1 JetBrains Mono,monospace;color:{col if merged else MUTED}">{num}</div>')
    els.append(f'<div class="a mono" style="left:1700px;top:{MAIN_Y + 70}px;font:600 20px/1 JetBrains Mono,monospace;color:{MUTED}">… 09</div>')
    ch = facts["ch3"]
    by = 470
    x0 = STX[1] + 50
    bx0, bx1 = 560, 1440
    n = len(ch)
    xs = [bx0 + (bx1 - bx0) * i / (n - 1) for i in range(n)]
    done = upto if upto else (1 if stage == "start" else n)
    svg.append(f'<path d="M{x0} {MAIN_Y} C{x0 + 90} {MAIN_Y} {x0 + 60} {by} {bx0} {by}" fill="none" stroke="{teal}" stroke-width="7"/>')
    svg.append(f'<line x1="{bx0}" y1="{by}" x2="{xs[done - 1]}" y2="{by}" stroke="{teal}" stroke-width="7"/>')
    mx = STX[2]
    if stage == "start":
        svg.append(f'<line x1="{xs[done - 1]}" y1="{by}" x2="{bx1}" y2="{by}" stroke="{teal}" stroke-width="4" stroke-dasharray="4 14" stroke-linecap="round" opacity=".6"/>')
        svg.append(f'<path d="M{bx1} {by} C{mx - 60} {by} {mx - 40} {MAIN_Y} {mx} {MAIN_Y}" fill="none" stroke="{teal}" stroke-width="4" stroke-dasharray="4 14" stroke-linecap="round" opacity=".6"/>')
    else:
        svg.append(f'<path d="M{bx1} {by} C{mx - 60} {by} {mx - 40} {MAIN_Y} {mx} {MAIN_Y}" fill="none" stroke="{teal}" stroke-width="7"/>')
        els.append(f'<div class="a mono" style="left:{mx - 640}px;top:{MAIN_Y - 70}px;width:600px;text-align:right;font:600 24px/1.3 JetBrains Mono,monospace;color:{teal};font-variant-ligatures:none">'
                   f'{facts["main3"]} Merge ep/03-the-index</div>')
        els.append(f'<div class="pill" style="left:{mx - 46}px;top:{MAIN_Y + 66}px;border-color:{INK};color:{INK}">main</div>')
        els.append(f'<div class="pill" style="left:{mx - 46}px;top:{MAIN_Y + 122}px;border-color:#a83a22;color:#a83a22">HEAD</div>')
    for i, x in enumerate(xs):
        filled = i < done
        svg.append(f'<circle cx="{x}" cy="{by}" r="{13 if filled else 9}" fill="{teal if filled else PAPER}" stroke="{teal}" stroke-width="4" opacity="{1 if filled else .55}"/>')
        if i in (0, 2, 5, 10, 14, n - 1) and not (upto and abs(i - (done - 1)) < 3):
            els.append(f'<div class="a" style="left:{x - 12}px;top:{by - 30}px;transform:rotate(-38deg);transform-origin:0 100%;white-space:nowrap;'
                       f'font:500 20px/1 Inter,sans-serif;color:{INK if filled else MUTED}">{html.escape(ch[i])}</div>')
    hx = xs[done - 1]
    px = min(hx - 60, 1180)
    els.append(f'<div class="pill" style="left:{px}px;top:{by + 44}px;height:76px;border-radius:38px;padding:0 30px;border-width:5px;border-color:{teal};color:{teal};font-size:40px">ep/03-the-index</div>')
    if stage == "start":
        els.append(f'<div class="pill" style="left:{px}px;top:{by + 136}px;height:56px;border-radius:28px;padding:0 22px;border-width:4px;border-color:#a83a22;color:#a83a22;font-size:30px">HEAD</div>')
        svg.append(f'<circle cx="{hx}" cy="{by}" r="24" fill="none" stroke="#a83a22" stroke-width="4"/>')
        h, msg = facts["c3"][done - 1]
        els.append(f'<div class="a mono" style="left:{max(96, min(hx - 260, 1180))}px;top:{by - (190 if done == 1 else 250)}px;padding:14px 22px;border-radius:14px;background:{INK};color:{PAPER};'
                   f'font:600 30px/1.2 JetBrains Mono,monospace;font-variant-ligatures:none;white-space:nowrap;box-shadow:0 16px 36px rgba(0,0,0,.18)">'
                   f'<span style="color:#e0a93a">{h}</span> {html.escape(msg)}'
                   f'<span style="color:#8fb487;margin-left:18px">{done}/{n}</span></div>')
        els.append(header("The index", "STARTING A BRANCH" if done == 1 else f"CHAPTER {done} OF {n}"))
        if done == 1:
            els.append(f'<div class="a mono" style="left:96px;top:230px;font:500 30px/1.3 JetBrains Mono,monospace;color:{MUTED}">$ git switch -c ep/03-the-index</div>')
    else:
        els.append(header("The index, merged.", "MERGING BACK INTO MAIN"))
        els.append(f'<div class="a mono" style="left:96px;top:230px;font:500 30px/1.3 JetBrains Mono,monospace;color:{MUTED}">$ git switch main &amp;&amp; git merge --no-ff ep/03-the-index</div>')
        els.append(f'<div class="a mono" style="left:1660px;top:{MAIN_Y - 150}px;font:600 22px/1.2 JetBrains Mono,monospace;color:{TONES["04"]}">next: 04 →</div>')
    els.append('<div class="lbl" style="left:96px;top:1010px">MOCKUP · STYLE A · METRO LINE · HASHES FROM A REAL DEMO REPO</div>')
    return page(f'<svg class="a" style="left:0;top:0" width="1920" height="1080">{"".join(svg)}</svg>{"".join(els)}')


# ---- Variant B: git log --graph, coloured by branch
def loggraph(stage):
    txt = facts[stage]
    rows = []
    for line in txt.splitlines():
        m = re.match(r"^([*|\\/ _]+?)\s*([0-9a-f]{7})?(.*)$", line)
        graph, h, rest = m.group(1), m.group(2) or "", m.group(3)
        g = ""
        for c, ch in enumerate(graph):
            col = INK if c == 0 else TONES["03"] if stage == "start" or "03" in line or True else MUTED
            col = INK if c == 0 else "#11655f"
            g += f'<span style="color:{col};font-weight:{800 if ch == "*" else 500}">{html.escape(ch)}</span>'
        rest = html.escape(rest)
        rest = re.sub(r"\((HEAD -&gt; [^,)]+|main|[^)]*)\)", lambda mm: f'<span style="color:#a83a22;font-weight:700">({mm.group(1)})</span>', rest, count=1)
        rest = rest.replace("Merge ", '<span style="color:#11655f;font-weight:700">Merge </span>')
        rows.append(f'<div style="white-space:pre">{g} <span style="color:#8a5a08">{h}</span>{rest}</div>')
    body = "".join(rows)
    panel = (f'<div class="a" style="left:96px;top:260px;width:1728px;border:2px solid #d3cab8;border-radius:16px;background:#f4efe6;overflow:hidden;'
             f'box-shadow:0 18px 40px rgba(60,50,30,.08)"><div style="height:50px;background:#e9e2d5;border-bottom:2px solid #d3cab8;display:flex;align-items:center;'
             f'padding-left:24px;gap:8px"><i style="width:12px;height:12px;border-radius:50%;background:#d9826f"></i><i style="width:12px;height:12px;border-radius:50%;background:#d8b25c"></i>'
             f'<i style="width:12px;height:12px;border-radius:50%;background:#8fb487"></i><span class="mono" style="margin-left:14px;font-size:20px;color:{MUTED}">~/how-git-works</span></div>'
             f'<div class="mono" style="padding:22px 28px;font:500 30px/1.5 JetBrains Mono,monospace;color:{INK};font-variant-ligatures:none">'
             f'<div><span style="color:#11655f;font-weight:700">$ </span>git log --graph --oneline</div>{body}</div></div>')
    head = header("The index", "WHERE WE ARE") if stage == "start" else header("The index, merged.", "WHERE WE ARE NOW")
    return page(head + panel + '<div class="lbl" style="left:96px;top:1010px">MOCKUP · STYLE B · GIT LOG --GRAPH · REAL OUTPUT FROM A DEMO REPO</div>')


JOBS = [("A-start", lambda: metro("start")), ("A-end", lambda: metro("end")), ("B-start", lambda: loggraph("start")), ("B-end", lambda: loggraph("end"))]
JOBS += [(f"A-ch{k:02d}", (lambda k=k: metro("start", k))) for k in (1, 4, 9, 14, 18)]
ONLY = sys.argv[1] if len(sys.argv) > 1 else ""
for name, fn in [j for j in JOBS if j[0].startswith(ONLY)]:
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(fn())
    subprocess.run(["npx", "--yes", "hyperframes@0.9.101", "snapshot", str(d), "--at", "0.5", "--no-end", "-o", str(d / "snap")], check=True, capture_output=True)
    png = sorted((d / "snap").glob("frame-*.png"))[0]
    (OUT / f"{name}.png").write_bytes(png.read_bytes())
    print("wrote", (OUT / f"{name}.png").relative_to(ROOT))
