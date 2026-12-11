#!/usr/bin/env python3
"""YouTube thumbnails for the series, 1280x720. Louder than the videos on purpose: they have to win in a feed.

  python3 -I tools/thumbs.py episodes/01-objects

Hashes and outputs come from the episode's facts file ({{key}}). Writes <episode>/thumbnail/<id>/index.html and
<episode>/thumbnails/<id>.png (via hyperframes snapshot).
Shared language: a saturated object colour, one huge word in Archivo Black, a real hash or real git output, the series badge.
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

EP = Path(sys.argv[1]).resolve()
E = json.loads((EP / "episode.json").read_text())
ROOT = Path(__file__).resolve().parent.parent
F = json.loads((ROOT / "demo/out/ep01.json").read_text())   # the episode 01 designs
F2 = json.loads((ROOT / "demo/out/ep02.json").read_text())
F3 = json.loads((ROOT / "demo/out/ep03.json").read_text())
F4 = json.loads((ROOT / "demo/out/ep04.json").read_text())
F5 = json.loads((ROOT / "demo/out/ep05.json").read_text())
W, H = 1280, 720
INK, PAPER = "#1d2029", "#f4efe4"
AMBER, TEAL, RED, VIOLET, BLUE = "#f2a516", "#13a398", "#e8462a", "#7b5ce0", "#3d86c6"

BASE = f"""
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; }}
#root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; font-family: "Inter", sans-serif; }}
.a {{ position: absolute; }}
.big {{ font-family: "Archivo Black", sans-serif; letter-spacing: -0.02em; line-height: 0.92; text-transform: uppercase; }}
.mono {{ font-family: "JetBrains Mono", monospace; }}
.badge {{ position: absolute; display: flex; align-items: center; gap: 12px; height: 54px; padding: 0 22px 0 16px; border-radius: 27px;
  font: 800 24px/1 "JetBrains Mono", monospace; letter-spacing: 0.08em; text-transform: uppercase; }}
.dots {{ display: inline-block; width: 40px; height: 22px; background:
  radial-gradient(circle, {RED} 5px, transparent 5.6px) 0 11px / 12px 12px no-repeat,
  radial-gradient(circle, {RED} 5px, transparent 5.6px) 14px 11px / 12px 12px no-repeat,
  radial-gradient(circle, {TEAL} 5px, transparent 5.6px) 28px 0 / 12px 12px no-repeat; }}
.card {{ position: absolute; border-radius: 18px; overflow: hidden; box-shadow: 0 24px 60px rgba(0,0,0,.35); }}
.tab {{ display: inline-block; padding: 6px 14px; border-radius: 8px; font: 800 22px/1 "JetBrains Mono", monospace; letter-spacing: .1em; color: #fff; }}
"""


def badge(ep="EP 01", bg=INK, fg=PAPER, x=40, y=36):
    return f'<div class="badge" style="left:{x}px;top:{y}px;background:{bg};color:{fg}"><span class="dots"></span>How Git Works · {ep}</div>'


def fill(s):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: F[m.group(1)], s)


T = {}

# 1. "Git is a database": the command and its real output, then what happened behind the scenes (5 wordings)
def hash_thumb(behind):
    return f"""
<div class="a" style="inset:0;background:{AMBER}"></div>
<div class="a" style="inset:0;background:repeating-linear-gradient(90deg,rgba(0,0,0,.05) 0 2px,transparent 2px 64px)"></div>
{badge()}
<div class="a big" style="left:40px;top:118px;font-size:112px;color:{INK}">Git is a<br>database.</div>
<div class="a mono" style="left:40px;top:340px;width:1200px;padding:20px 26px;border-radius:16px;background:{INK};font-size:34px;font-weight:700;line-height:1.45;color:{PAPER}">
<span style="color:{TEAL}">$</span> echo hello | git hash-object -w --stdin<br><span style="color:{AMBER}">{F['hello_hash'][:7]}</span><span style="color:#8f97a8">{F['hello_hash'][7:]}</span></div>
{behind}
<div class="a" style="left:930px;top:40px;width:300px;height:300px;border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center;
  transform:rotate(-8deg);box-shadow:0 30px 70px rgba(0,0,0,.35)"><div class="big" style="font-size:50px;color:{AMBER};text-align:center">every<br>file =<br>a hash</div></div>
"""


def chip(t, bg=INK, fg=PAPER):
    return f'<span style="display:inline-block;padding:14px 20px;border-radius:12px;background:{bg};color:{fg}">{t}</span>'


ARROW = f'<span style="margin:0 14px;color:{INK}">→</span>'
H7 = F["hello_hash"]
BEHIND = {
    "hash-v1": f'<div class="a mono" style="left:40px;top:540px;font-size:34px;font-weight:800;white-space:nowrap">'
               f'{chip("blob 6\\0hello")}{ARROW}{chip("SHA-1", RED, "#fff")}{ARROW}{chip("zlib", TEAL, "#fff")}{ARROW}{chip("objects/" + H7[:2] + "/" + H7[2:6] + "…")}</div>',
    "hash-v2": f'<div class="a big" style="left:40px;top:540px;font-size:72px;color:{INK}">Your content <span style="color:#fff">is</span> the key.</div>',
    "hash-v3": f'<div class="a big" style="left:40px;top:540px;font-size:64px;color:{INK}">6 bytes in → 40 hex out<br><span style="color:#fff">→ 1 file on disk</span></div>',
    "hash-v4": f'<div class="a big" style="left:40px;top:540px;font-size:64px;color:{INK}">Same bytes, same hash.<br><span style="color:#fff">On every machine on earth.</span></div>',
    "hash-v5": f'<div class="a big" style="left:40px;top:540px;font-size:64px;color:{INK}">Hashed. Compressed.<br><span style="color:#fff">Filed under <span style="text-transform:none;font-family:JetBrains Mono,monospace;font-weight:800">ce/</span>.</span></div>',
}
for k, v in BEHIND.items():
    T[k] = hash_thumb(v)

# 1b. The chosen "database" thumbnail (from hash-v2): the familiar commands on the right, what is behind them on the left
def covers(head, size=104, banner=("What really happens", "behind the commands you know"), ep="EP 01", term=None, tagline=None):
    term = term or (f'<span style="color:{TEAL}">$</span> echo hello | git hash-object -w --stdin<br><span style="color:{AMBER}">{F["hello_hash"][:7]}</span>'
                    f'<span style="color:#8f97a8">{F["hello_hash"][7:]}</span>')
    tagline = tagline or 'Your content <span style="color:#fff">is</span> the key.'
    return f"""
<div class="a" style="inset:0;background:{AMBER}"></div>
<div class="a" style="inset:0;background:repeating-linear-gradient(90deg,rgba(0,0,0,.05) 0 2px,transparent 2px 64px)"></div>
{badge(ep)}
<div class="a big" style="left:40px;top:118px;width:820px;font-size:{size}px;color:{INK}">{head}</div>
<div class="a mono" style="left:870px;top:36px;width:370px;font-size:20px;font-weight:800;letter-spacing:.12em;color:rgba(29,32,41,.75);text-align:right">COMMANDS YOU ALREADY USE</div>
""" + "".join(
    f'<div class="a mono" style="left:{870 + (k % 2) * 30}px;top:{76 + k * 62}px;width:330px;padding:7px 18px;border-radius:12px;background:rgba(29,32,41,.12);'
    f'border:3px solid {INK};font-size:28px;font-weight:800;color:{INK};transform:rotate({(-2, 2, -1, 3)[k]}deg)">$ git {c}</div>'
    for k, c in enumerate(("add", "commit", "merge", "rebase"))) + f"""
<div class="a mono" style="left:40px;top:340px;width:1200px;padding:20px 26px;border-radius:16px;background:{INK};font-size:34px;font-weight:700;line-height:1.45;color:{PAPER}">
{term}</div>
<div class="a big" style="left:40px;top:520px;font-size:72px;color:{INK}">{tagline}</div>
<div class="a" style="left:0;top:628px;width:{W}px;height:92px;background:{INK};display:flex;align-items:center;padding:0 40px;gap:18px">
  <span class="big" style="font-size:34px;color:{PAPER};white-space:nowrap">{banner[0]}</span>
  <span class="big" style="font-size:34px;color:{AMBER};white-space:nowrap">{banner[1]}</span></div>
"""


T["database"] = covers("Git is a<br>database.")
for k, (head, size) in enumerate([
        ("Lifting the<br>covers on git.", 82),
        ("Git: under<br>the hood.", 104),
        ("Behind every<br><span style='color:#fff'>git</span> command.", 96),
        ("What git does<br>when you hit enter.", 64),
        ("Inside git,<br>byte by byte.", 86)], 1):
    T[f"covers-v{k}"] = covers(head, size, ("Episode 01", "Hashing and objects"))

# Episode 02: same template, the real gc numbers
_cv = dict(l.split(": ") for l in F2["count_after"].splitlines())
_before = dict(l.split(": ") for l in F2["count_before"].splitlines())
T["ep02-final"] = covers("Git: under<br>the hood.", 104, ("Episode 02", "Packfiles"), ep="EP 02",
                         term=f'<span style="color:{TEAL}">$</span> git gc &amp;&amp; git count-objects -vH<br>'
                              f'<span style="color:#8f97a8">in-pack: {_cv["in-pack"]} · size-pack:</span> <span style="color:{AMBER}">{_cv["size-pack"]}</span>'
                              f'<span style="color:#8f97a8"> (was {_before["size"]})</span>',
                         tagline=f'<span style="color:#fff">{int(F2["loose_kib"]) / int(F2["size_pack_kib"]):.0f}×</span> smaller. Nothing lost.')  # loose vs packed, as on screen

# Episode 04: same template, four takes on refs and the reflog (real output from demo/ep04.py)
def _t(cmd, out, outcol=None):
    return (f'<span style="color:{TEAL}">$</span> {html.escape(cmd)}<br>'
            f'<span style="color:{outcol or AMBER};font-variant-ligatures:none">{html.escape(out)}</span>')


_lost = next(l for l in F4["reflog"].splitlines() if "HEAD@{1}" in l)
_unr = next(l for l in F4["fsck_unreach"].splitlines() if "commit" in l)
for k, (term, tag) in enumerate([
        (_t("cat .git/refs/heads/main", F4["ref_main"]), f'A branch is <span style="color:#fff">{F4["ref_main_bytes"]} bytes</span>.'),
        (_t("cat .git/HEAD", F4["head_file"]), 'A pointer to a <span style="color:#fff">pointer</span>.'),
        (_t("git reflog", _lost), 'Deleted? <span style="color:#fff">Not really.</span>'),
        (_t("git fsck --unreachable --no-reflogs", _unr[:46] + "…"), 'Not gone. <span style="color:#fff">Unreachable.</span>')], 1):
    T[f"ep04-v{k}"] = covers("Git: under<br>the hood.", 104, ("Episode 04", "Refs, HEAD and the reflog"), ep="EP 04", term=term, tagline=tag)

# Episode 03: same template, four takes on the index (real output from demo/ep03.py)
_stg = next(l for l in F3["ls_stage"].splitlines() if l.endswith("greet.py")).replace("\t", " ")
for k, (term, tag) in enumerate([
        (_t("git status --short", F3["status_mm"]), 'One file. <span style="color:#fff">Three versions.</span>'),
        (_t("head -c 4 .git/index", F3["index_magic"]), 'The index is <span style="color:#fff">a file.</span>'),
        (_t("git ls-files --stage", _stg).replace(f'<span style="color:{AMBER}', f'<span style="font-size:28px;color:{AMBER}', 1),
         'Staged means <span style="color:#fff">stored.</span>'),
        (_t("git status --short", F3["conflict_status"], RED), 'Mid-merge? <span style="color:#fff">Three copies.</span>')], 1):
    T[f"ep03-v{k}"] = covers("Git: under<br>the hood.", 104, ("Episode 03", "The index"), ep="EP 03", term=term, tagline=tag)

# Episode 05: same template, four takes on diff algorithms (real output from demo/ep05.py)
GRN = "#6cc56a"
def _dl(text):   # a diff on one line: - red, + green, context grey
    return " ".join(f'<span style="color:{RED if l[0] == "-" else GRN if l[0] == "+" else "#8f97a8"}">{html.escape(l.strip() if l[0] == " " else l)}</span>'
                    for l in text.splitlines()[1:])
_rn = F5["rename_status"].split("\t")
_wd = F5["word_diff"].splitlines()[1]
for k, (term, tag) in enumerate([
        (f'<span style="color:{TEAL}">$</span> git diff --no-index a.txt b.txt<br><span style="font-variant-ligatures:none">{_dl(F5["my_git_hunk"])}</span>',
         'Diffs are <span style="color:#fff">calculated.</span>'),
        (_t("git diff --shortstat --diff-algorithm=patience", F5["c_patience_stat"]), 'Shortest ≠ <span style="color:#fff">clearest.</span>'),
        (_t("git diff --word-diff", _wd[:_wd.index(" hello") + 6] + " …"), 'Not stored. <span style="color:#fff">Computed.</span>'),
        (_t("git diff -M --name-status", f"{_rn[0]}  {_rn[1]} → {_rn[2]}"), 'Git has no <span style="color:#fff">renames.</span>')], 1):
    T[f"ep05-v{k}"] = covers("Git: under<br>the hood.", 104, ("Episode 05", "Diff algorithms"), ep="EP 05", term=term, tagline=tag)

# 2. The real error, huge
T["fatal"] = f"""
<div class="a" style="inset:0;background:{INK}"></div>
{badge(bg=PAPER, fg=INK)}
<div class="a mono" style="left:40px;top:130px;width:1200px;font-size:40px;font-weight:700;color:#9aa3b5">$ git cat-file -p {F['amb_p5']}</div>
<div class="a mono" style="left:40px;top:200px;width:1200px;font-size:72px;font-weight:800;line-height:1.05;color:{RED}">fatal: Not a valid<br>object name {F['amb_p5']}</div>
<div class="a big" style="left:40px;top:420px;font-size:118px;color:{PAPER}">How short<br>is too short?</div>
<div class="a" style="right:40px;top:120px;width:200px;height:200px;border-radius:50%;background:{AMBER};display:flex;align-items:center;justify-content:center;
  transform:rotate(10deg)"><div class="big" style="font-size:110px;color:{INK}">4?</div></div>
"""

# 3. The four objects
cards = [("BLOB", AMBER, "print('hello')", F["hellopy_short"]), ("TREE", TEAL, "hello.py\nREADME.md", F["t1_short"]),
         ("COMMIT", RED, "tree f01e909\nFirst commit", F["c1_short"]), ("TAG", VIOLET, "v1.0", F["tag_short"])]
cs = ""
for k, (name, col, body, h) in enumerate(cards):
    x, y, rot = 60 + k * 300, 300 + (k % 2) * 40, (-6, 4, -3, 7)[k]
    cs += (f'<div class="card" style="left:{x}px;top:{y}px;width:270px;height:300px;background:{PAPER};border:5px solid {col};transform:rotate({rot}deg)">'
           f'<div style="background:{col};padding:16px 18px"><span class="tab" style="background:{INK}">{name}</span></div>'
           f'<div class="mono" style="padding:18px;font-size:26px;font-weight:800;color:{col}">{h}</div>'
           f'<div class="mono" style="padding:0 18px;font-size:22px;line-height:1.4;color:{INK};white-space:pre">{body}</div></div>')
T["four"] = f"""
<div class="a" style="inset:0;background:{PAPER}"></div>
<div class="a" style="inset:0;background:radial-gradient(circle, rgba(29,32,41,.12) 2px, transparent 2.6px) 0 0 / 32px 32px"></div>
{badge()}
<div class="a big" style="left:40px;top:120px;font-size:124px;color:{INK}">Just <span style="color:{RED}">4</span> things.</div>
{cs}
"""

# 4. Rename = free
T["rename"] = f"""
<div class="a" style="inset:0;background:{TEAL}"></div>
{badge()}
<div class="a big" style="left:40px;top:120px;font-size:120px;color:#fff">Rename a<br>1 GB file.</div>
<div class="a big" style="left:40px;top:370px;font-size:80px;color:{INK}">Repo grows:</div>
<div class="a big" style="left:40px;top:460px;font-size:200px;color:{AMBER};text-shadow:0 8px 0 {INK}">≈ 0 B</div>
<div class="card" style="left:780px;top:110px;width:440px;height:200px;background:{PAPER};border:5px solid {INK}">
  <div style="background:{AMBER};padding:14px 18px"><span class="tab" style="background:{INK}">BLOB {F['hellopy_short']}</span></div>
  <div class="mono" style="padding:22px;font-size:34px;font-weight:800;color:{INK}">same bytes</div></div>
<div class="card" style="left:740px;top:440px;width:240px;height:150px;background:{PAPER};border:5px solid {INK};transform:rotate(-5deg)">
  <div class="mono" style="padding:22px;font-size:30px;font-weight:800;color:{INK}">hello.py</div></div>
<div class="card" style="left:1005px;top:440px;width:240px;height:150px;background:{PAPER};border:5px solid {INK};transform:rotate(5deg)">
  <div class="mono" style="padding:22px;font-size:30px;font-weight:800;color:{RED}">greet.py</div></div>
<svg class="a" style="left:0;top:0" width="{W}" height="{H}"><g stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round">
  <path d="M860 440 L940 320"/><path d="M1120 430 L1060 320"/></g></svg>
"""

# 5. Series brand: the metro line, episode 01 lit
st = ""
cols = [AMBER, AMBER, TEAL, BLUE, TEAL, RED, RED, VIOLET, BLUE]
for k in range(9):
    x = 80 + k * 140
    lit = k == 0
    st += (f'<div class="a" style="left:{x - (34 if lit else 22)}px;top:{560 - (34 if lit else 22)}px;width:{68 if lit else 44}px;height:{68 if lit else 44}px;border-radius:50%;'
           f'background:{cols[k] if lit else INK};border:6px solid {cols[k]}"></div>'
           f'<div class="a mono" style="left:{x - 40}px;top:612px;width:80px;text-align:center;font-size:24px;font-weight:800;color:{PAPER if lit else "#8f97a8"}">0{k + 1}</div>')
T["series"] = f"""
<div class="a" style="inset:0;background:{INK}"></div>
<div class="a" style="left:80px;top:556px;width:1120px;height:8px;background:#3a4050"></div>
<div class="a" style="left:-200px;top:-260px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(242,165,22,.35),rgba(242,165,22,0) 65%)"></div>
{badge(bg=AMBER, fg=INK)}
<div class="a big" style="left:40px;top:130px;font-size:200px;color:{PAPER}">How Git</div>
<div class="a big" style="left:40px;top:300px;font-size:200px;color:{AMBER}">Works</div>
<div class="a" style="left:900px;top:330px;transform:rotate(6deg);background:{RED};color:#fff;padding:18px 26px;border-radius:14px">
  <div class="big" style="font-size:54px">01</div><div class="mono" style="font-size:24px;font-weight:800;margin-top:8px">HASHING &amp; OBJECTS</div></div>
{st}
"""

out = EP / "thumbnails"
out.mkdir(exist_ok=True)
ONLY = sys.argv[2] if len(sys.argv) > 2 else ""
PREFIX = {"02-packfiles": "ep02-", "03-index": "ep03-", "04-refs": "ep04-", "05-diff": "ep05-"}.get(EP.name)
T = {k: v for k, v in T.items() if (k.startswith(PREFIX) if PREFIX else not k.startswith("ep0"))}
for tid, body in T.items():
    if not tid.startswith(ONLY):
        continue
    d = EP / "thumbnail" / tid
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(f"""<!doctype html>
<!-- GENERATED by tools/thumbs.py -->
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width={W}, height={H}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{BASE}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="1" data-width="{W}" data-height="{H}">{fill(body)}</div>
<script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script></body></html>
""")
    snap = d / "snap"
    subprocess.run(["npx", "--yes", "hyperframes@0.9.101", "snapshot", str(d), "--at", "0.5", "--no-end", "--describe", "false", "-o", str(snap)],
                   check=True, capture_output=True)
    png = sorted(snap.glob("frame-*.png"))[0]
    shutil.copy(png, out / f"{tid}.png")
    print("wrote", (out / f"{tid}.png").relative_to(EP.parent.parent))
