#!/usr/bin/env python3
"""Writes scenes/*.json for episode 02 from demo/out/ep02.json. Run after demo/ep02.py, then tools/build.py."""
import json
import math
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import epkit  # noqa: E402

F = json.loads((EP / "../../demo/out/ep02.json").read_text())
SER = json.loads((EP / "../../design/branch-merge/facts.json").read_text())   # the series as a real git history
BRANCH = {"type": "branchline", "num": "02", "branch": "ep/02-packfiles", "commits": SER["c2"], "merge_hash": SER["main2"], "labels": [0, 3, 7, 12, 16, 19]}
S = {}

S["s01"] = [
    {"type": "statement", "y": 230, "size": 130, "text": "How Git *Works*", "at": 0.2, "out": "Last time we saw"},
    {"type": "strip", "x": 400, "y": 300, "w": 260, "h": 90, "gap": 30, "size": 32, "tokens": ["blob", "tree", "commit", "tag"],
     "tones": ["blob", "tree", "commit", "tag"], "label": "EPISODE 01 · EVERY VERSION, STORED WHOLE", "at": "Last time we saw", "out": "That raises an obvious"},
    {"type": "statement", "y": 250, "size": 76, "text": "Why isn't every repo *enormous*?", "at": "If every version is stored", "out": "This is episode two"},
    dict(BRANCH, mode="start", at="This is episode two", branch_at="packfiles, and how"),
]

S["s02"] = [
    {"type": "bgword", "text": "inventory.csv", "y": 620, "size": 240},
    {"type": "object", "x": 160, "y": 170, "w": 700, "kind": "blob", "title": "inventory.csv",
     "lines": ["id,item,count,price", "0001,item-356a19,7,3.70", "0002,item-da4b92,14,7.40", "…", f"{int(F['csv_lines']) - 1:,} rows + header · {F['csv_kib']} KiB"],
     "size": 26, "at": "One file, inventory"},
    {"type": "stat", "x": 960, "y": 180, "w": 800, "align": "left", "value": 40, "size": 150, "tone": "commit", "label": "COMMITS OF THE SAME FILE",
     "at": "We commit it forty times"},
    {"type": "chip", "x": 960, "y": 420, "w": 800, "h": 80, "size": 30, "text": "3 rows changed per commit", "tone": "tree", "at": "each commit changes just three rows"},
    {"type": "term", "x": 160, "y": 590, "w": 1600, "size": 28, "title": "~/inventory", "at": "Ask git what changed",
     "lines": [{"cmd": "git diff --shortstat HEAD~1 HEAD", "at": "Ask git what changed"},
               {"print": F["diff_stat_last"].strip(), "tone": "tree", "at": "one file, three insertions"}]},
    {"type": "marker", "x": 960, "y": 410, "w": 800, "h": 100, "style": "circle", "tone": "commit", "at": "each version is a brand new blob"},
]

S["s03"] = [
    {"type": "term", "x": 160, "y": 170, "w": 760, "size": 26, "title": "before gc", "at": "Git count-objects reports",
     "lines": [{"cmd": "git count-objects -vH", "at": "Git count-objects reports"},
               {"print": F["count_before"], "at": "one hundred twenty one loose"}]},
    {"type": "bars", "x": 980, "y": 200, "w": 780, "max": 80, "label_w": 230, "rows": [
        {"label": "raw", "value": float(F["blob_raw_kib"]), "text": f"{F['blob_raw_kib']} KiB", "tone": "muted", "at": "seventy eight kilobytes shrinks"},
        {"label": "zlib", "value": float(F["blob_loose_kib"]), "text": f"{F['blob_loose_kib']} KiB", "tone": "blob", "at": "shrinks to thirty six"}]},
    {"type": "text", "x": 980, "y": 380, "w": 780, "size": 26, "color": "muted", "font": "mono", "text": f"one version · {F['zlib_ratio']}× smaller with zlib",
     "at": "a bit over two times"},
    {"type": "assemble", "n": 40, "x": 980, "y": 450, "w": 780, "h": 260, "cw": 90, "ch": 50, "tones": ["blob"], "at": "forty nearly identical copies"},
    {"type": "stat", "x": 160, "y": 640, "w": 760, "align": "left", "value": float(F["raw_total_kib"]), "suffix": " KiB", "size": 100, "tone": "commit",
     "label": "RAW CONTENT, ALL 40 VERSIONS", "at": "The raw content adds up"},
]

S["s04"] = [
    {"type": "statement", "y": 160, "size": 60, "text": "git gc: *garbage collect* (mostly tidying)", "at": "Now run git gc", "out": "All one hundred twenty one"},
    {"type": "assemble", "n": int(F["loose_count"]), "x": 160, "y": 170, "w": 1600, "h": 520, "cw": 64, "ch": 36,
     "pack": "written into a single file", "pack_x": 360, "pack_y": 420, "pack_w": 1200, "at": "All one hundred twenty one", "out": "Count again"},
    {"type": "text", "x": 360, "y": 500, "w": 1200, "align": "center", "size": 30, "font": "mono", "color": "ink", "text": "pack-….pack",
     "at": "called a packfile", "out": "Count again"},
    {"type": "term", "x": 160, "y": 200, "w": 760, "size": 26, "title": "after gc", "at": "Count again",
     "lines": [{"cmd": "git gc && git count-objects -vH", "at": "Count again"}, {"print": F["count_after"], "at": "zero loose objects"}]},
    {"type": "stat", "x": 1000, "y": 240, "w": 760, "value": float(F["size_pack_kib"]), "suffix": " KiB", "size": 150, "tone": "tree", "label": "ONE PACK, 121 OBJECTS",
     "at": "the pack is seventy six"},
    {"type": "statement", "x": 1000, "y": 560, "w": 760, "size": 44, "text": "~1.9 MiB → 76 KiB,\n*nothing lost*.", "at": "From almost two megabytes"},
]

S["s05"] = [
    {"type": "bars", "x": 160, "y": 200, "w": 1600, "max": float(F["raw_total_kib"]), "label_w": 380, "rh": 80, "gap": 40, "rows": [
        {"label": "raw content", "value": float(F["raw_total_kib"]), "text": f"{F['raw_total_kib']} KiB", "tone": "muted", "at": "The raw content of every"},
        {"label": "loose objects", "value": float(F["loose_kib"]), "text": f"{F['loose_kib']} KiB", "tone": "blob", "at": "Stored as loose, compressed"},
        {"label": "packfile", "value": float(F["pack_kib"]), "text": f"{F['pack_kib']} KiB", "tone": "tree", "at": "Stored in a packfile"}]},
    {"type": "stat", "x": 160, "y": 560, "w": 800, "align": "left", "value": int(F["savings_x"]), "suffix": "× smaller", "size": 130, "tone": "commit",
     "label": "THAN THE RAW CONTENT", "at": "That is about forty four"},
    {"type": "statement", "x": 1000, "y": 600, "w": 760, "align": "left", "size": 44, "text": "Compression alone\ncan't do *that*.", "at": "Compression alone cannot"},
]

S["s06"] = [
    {"type": "files", "x": 160, "y": 190, "w": 1600, "size": 30, "rows": [
        {"name": ".git/objects/pack/", "kind": "dir", "at": "Look in dot git"},
        {"name": F["pack_files"].split("\n")[1], "depth": 1, "kind": "blob", "note": "the objects", "tone": "blob", "at": "The dot pack file", "hl": "The dot pack file"},
        {"name": F["pack_files"].split("\n")[0], "depth": 1, "kind": "file", "note": "the index", "tone": "ref", "at": "The dot idx file", "hl": "The dot idx file"},
        {"name": F["pack_files"].split("\n")[2], "depth": 1, "kind": "file", "note": "reverse index", "tone": "tag", "at": "And the dot rev", "hl": "And the dot rev"}]},
    {"type": "chip", "x": 160, "y": 520, "w": 1600, "h": 90, "size": 32, "text": "name = checksum of the pack's contents", "tone": "commit", "at": "The name is a checksum"},
    {"type": "statement", "y": 680, "size": 48, "text": "Packs are named by what's *inside*, too.", "at": "a pack is named by"},
]

S["s07"] = [
    {"type": "text", "x": 160, "y": 160, "w": 1600, "size": 26, "font": "mono", "color": "muted", "text": f"{F['pack_name'][:24]}… · first 12 bytes", "at": "The pack file's format"},
    {"type": "hexdump", "x": 160, "y": 220, "bytes": F["pack_head_hex"], "cell": 80, "gap": 12, "size": 30, "ascii": "PACK · 2 · 121",
     "ascii_at": "here one hundred twenty one", "at": "The pack file's format", "groups": [
        {"from": 0, "to": 3, "label": "magic: P A C K", "tone": "commit", "at": "The first four bytes"},
        {"from": 4, "to": 7, "label": "version 2", "tone": "ref", "at": "The next four give the version"},
        {"from": 8, "to": 11, "label": f"{F['pack_count']} objects", "tone": "tree", "at": "the number of objects"}]},
    {"type": "flow", "x": 160, "y": 520, "w": 1600, "h": 130, "title_size": 30, "sub_size": 22, "items": [
        {"title": "header", "sub": "12 bytes", "tone": "commit", "at": "Then come the objects"},
        {"title": "objects…", "sub": "type + size, then data", "tone": "blob", "at": "each with a small header"},
        {"title": "checksum", "sub": "20 bytes", "tone": "tree", "at": "at the very end"}]},
    {"type": "chip", "x": 160, "y": 720, "w": 1600, "h": 80, "size": 28, "text": "damaged pack → caught immediately", "tone": "tree", "at": "so a damaged pack"},
]

S["s08"] = [
    {"type": "statement", "y": 150, "size": 56, "text": "Store a *recipe*, not the whole thing.", "at": "Here is the trick"},
    {"type": "delta", "x": 160, "y": 330, "w": 1600, "bh": 74, "gap": 170, "at": "called its base", "target_at": "The recipe has only two",
     "base": [{"len": 30, "text": "rows 1 – 900", "tone": "blob"}, {"len": 3, "text": "", "tone": "blob"}, {"len": 40, "text": "rows 904 – 2,100", "tone": "blob"},
              {"len": 27, "text": "rows 2,101 – 3,000", "tone": "blob"}],
     "target": [{"kind": "copy", "len": 30, "from": 0, "text": "copy 0 + 27,000", "at": "Copy, which says"},
                {"kind": "insert", "len": 3, "text": "+", "at": "And insert, which says"},
                {"kind": "copy", "len": 67, "from": 33, "text": "copy 27,100 + 53,000", "at": "Copy, which says", "delay": 0.4}]},
    {"type": "chip", "x": 160, "y": 720, "w": 760, "h": 80, "size": 28, "text": "copy: offset + length from the base", "tone": "tree", "at": "Copy, which says"},
    {"type": "chip", "x": 1000, "y": 720, "w": 760, "h": 80, "size": 28, "text": "insert: brand new bytes", "tone": "commit", "at": "And insert, which says"},
    {"type": "text", "x": 160, "y": 820, "w": 1600, "size": 22, "color": "muted", "font": "mono", "text": "ILLUSTRATIVE OFFSETS", "at": "The recipe has only two"},
]

rows = [l.split() for l in F["batch_check"].splitlines()]
S["s09"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1600, "size": 23, "title": "~/inventory", "at": "Ask git for the size",
     "lines": [{"cmd": "git cat-file --batch-check='%(objectname:short) %(objectsize) %(objectsize:disk) %(deltabase:short)'", "at": "Ask git for the size"}]
              + [{"print": f"{r[0][:7]}  {r[2]:>6}  {r[3]:>6}  {('whole' if set(r[4]) == {'0'} else 'delta of ' + r[4][:7])}",
                  "tone": "blob" if set(r[4]) == {"0"} else "tree", "at": "Every version is eighty", "delay": 0.15 * k} for k, r in enumerate(rows)]},
    {"type": "swap", "x": 160, "y": 560, "w": 760, "h": 120, "size": 64, "align": "left", "font": "sans", "weight": 800,
     "states": [{"text": f"{int(F['full_size']):,} bytes", "tone": "muted", "at": "Every version is eighty"},
                {"text": f"{int(F['full_disk']):,} on disk", "tone": "blob", "at": "The newest one takes"},
                {"text": f"{F['delta_disk']} bytes", "tone": "commit", "at": "The version before it takes"}]},
    {"type": "chip", "x": 1000, "y": 580, "w": 760, "h": 84, "size": 30, "text": f"delta base: {F['delta_base']} (the newest)", "tone": "tree", "at": "git even tells us its base"},
    {"type": "camera", "at": "Forty four", "zoom": 0.05, "slideY": 60, "origin": "30% 70%", "reset": "It is a delta"},
]

S["s10"] = [
    {"type": "dag", "r": 30, "nodes": [
        {"id": f"v{k}", "x": 300 + k * 330, "y": 420, "label": l, "sub": s, "tone": t, "at": "Notice the direction", "delay": 0.12 * k,
         **({"parents": [f"v{k + 1}"], "edge": "tree"} if k < 4 else {})}
        for k, (l, s, t) in enumerate([("v36", "delta", "tree"), ("v37", "delta", "tree"), ("v38", "delta", "tree"), ("v39", "delta", "tree"), ("v40", "stored whole", "blob")])],
     "refs": [{"name": "newest", "node": "v4", "tone": "blob", "at": "The newest version is stored"}]},
    {"type": "text", "x": 300, "y": 300, "w": 1320, "align": "center", "size": 26, "font": "mono", "color": "tree", "text": "older versions point forward to newer bases →",
     "at": "older versions are deltas"},
    {"type": "split", "y": 590, "h": 220, "at": "You might expect",
     "left": {"title": "you'd expect", "lines": ["oldest whole,", "newer = deltas"], "tone": "muted", "at": "You might expect"},
     "right": {"title": "git does", "lines": ["newest whole,", "older = deltas"], "tone": "tree", "at": "Git usually does the opposite"}},
    {"type": "statement", "y": 180, "size": 40, "text": "The version you need most is the *fastest* to get.", "at": "Because you read recent"},
]

chains = [(int(l.split("=")[1].split(":")[0]), int(l.split(":")[1].split()[0])) for l in F["vp_chains"].splitlines()]
S["s11"] = [
    {"type": "dag", "r": 26, "nodes": [
        {"id": "w", "x": 260, "y": 260, "label": "whole", "tone": "blob", "at": "A delta's base can itself"},
        {"id": "d1", "x": 520, "y": 260, "label": "Δ", "tone": "tree", "parents": ["w"], "at": "forming a chain"},
        {"id": "d2", "x": 780, "y": 260, "label": "Δ", "tone": "tree", "parents": ["d1"], "at": "forming a chain", "delay": 0.2},
        {"id": "d3", "x": 1040, "y": 260, "label": "Δ", "tone": "tree", "parents": ["d2"], "at": "forming a chain", "delay": 0.4}]},
    {"type": "text", "x": 1120, "y": 240, "w": 640, "size": 26, "font": "mono", "color": "ink", "text": "read = whole + Δ + Δ + Δ", "at": "applies each recipe in turn"},
    {"type": "bars", "x": 160, "y": 420, "w": 1100, "max": 3, "label_w": 230, "rh": 16, "gap": 3, "size": 16, "rows": [
        {"label": f"chain {n}", "value": c, "text": str(c), "tone": "tree", "at": "Our pack has thirty eight", "delay": 0.04 * k} for k, (n, c) in enumerate(chains)]},
    {"type": "stat", "x": 1300, "y": 430, "w": 460, "value": int(F["vp_deltas"]), "size": 110, "tone": "tree", "label": "DELTAS IN OUR PACK", "at": "Our pack has thirty eight"},
    {"type": "stat", "x": 1300, "y": 650, "w": 460, "value": 50, "size": 90, "tone": "commit", "label": "DEFAULT MAX DEPTH", "at": "The default limit is fifty"},
]

S["s12"] = [
    {"type": "strip", "x": 160, "y": 260, "w": 120, "h": 70, "gap": 10, "size": 20,
     "tokens": ["commit", "commit", "tree", "tree", "a.csv", "a.csv", "a.csv", "a.csv", "a.csv", "a.csv", "a.csv", "b.md", "b.md"],
     "tones": ["commit", "commit", "tree", "tree"] + ["blob"] * 7 + ["muted", "muted"], "label": "SORTED: TYPE → NAME → SIZE", "at": "Instead git sorts the objects", "stagger": 0.04},
    {"type": "marker", "x": 150, "y": 250, "w": 1300, "h": 90, "style": "box", "tone": "ref", "at": "Then it slides a window", "out": "For each object it tries"},
    {"type": "marker", "x": 410, "y": 250, "w": 1300, "h": 90, "style": "box", "tone": "ref", "at": "For each object it tries"},
    {"type": "text", "x": 1330, "y": 360, "w": 300, "align": "center", "size": 24, "font": "mono", "color": "commit", "text": "↑ current object", "at": "For each object it tries"},
    {"type": "cards", "y": 470, "h": 170, "cols": 3, "title_size": 34, "sub_size": 26, "items": [
        {"title": "window = 10", "lines": ["candidates tried per object"], "tone": "ref", "at": "tries the ten objects"},
        {"title": "depth ≤ 50", "lines": ["longest chain allowed"], "tone": "tree", "at": "keeps whichever gives"},
        {"title": "smallest wins", "lines": ["the delta that's shortest"], "tone": "commit", "at": "keeps whichever gives"}]},
    {"type": "statement", "y": 720, "size": 44, "text": "Simple, fast, *remarkably effective*.", "at": "Simple, fast, and remarkably"},
]

fan = json.loads(F["idx_fan"])
S["s13"] = [
    {"type": "hexdump", "x": 160, "y": 180, "bytes": F["idx_head_hex"], "cell": 74, "gap": 10, "size": 28, "at": "It starts with a magic", "groups": [
        {"from": 0, "to": 3, "label": "magic ff 't' 'O' 'c'", "tone": "commit", "at": "It starts with a magic"},
        {"from": 4, "to": 7, "label": "version 2", "tone": "ref", "at": "and a version"}]},
    {"type": "bars", "x": 160, "y": 380, "w": 1600, "max": 121, "label_w": 200, "rh": 26, "gap": 6, "size": 20, "rows": [
        {"label": f"fan[{b:02x}]", "value": fan[b], "text": str(fan[b]), "tone": "ref" if b != 255 else "commit", "at": "then a fan-out table", "delay": 0.06 * k}
        for k, b in enumerate([0x00, 0x1f, 0x3f, 0x5f, 0x7f, 0x9f, 0xbf, 0xdf, 0xff])]},
    {"type": "chip", "x": 160, "y": 700, "w": 760, "h": 80, "size": 28, "text": "fan[n] = objects with first byte ≤ n", "tone": "ref", "at": "Entry number n says"},
    {"type": "chip", "x": 1000, "y": 700, "w": 760, "h": 80, "size": 28, "text": f"fan[ff] = {F['idx_fan_ff']} = every object", "tone": "commit", "at": "the last entry is simply"},
]

ids = json.loads(F["pack_ids_sorted"])
S["s14"] = [
    {"type": "bsearch", "x": 260, "y": 170, "h": 640, "items": ids, "target": F["blob_last_short"], "at": "Because the names are sorted",
     "search_at": "Look at the middle name", "every": 1.6, "label_w": 600},
    {"type": "hash", "x": 1000, "y": 180, "size": 34, "text": F["blob_last_short"], "short": 7, "tone": "blob", "label": "LOOKING FOR", "decode": True, "at": "Because the names are sorted"},
    {"type": "list", "x": 1000, "y": 380, "w": 760, "size": 28, "tone": "ref", "items": [
        {"text": "smaller → drop the top half", "at": "If the one you want is smaller"},
        {"text": "bigger → drop the bottom half", "at": "If it is bigger"},
        {"text": f"{len(ids)} names → ≤ {math.ceil(math.log2(len(ids) + 1))} steps", "at": "so one hundred twenty one names"}]},
    {"type": "chip", "x": 1000, "y": 640, "w": 760, "h": 84, "size": 28, "text": "fan-out = a head start", "tone": "commit", "at": "And the fan-out table"},
]

S["s15"] = [
    {"type": "bars", "x": 160, "y": 220, "w": 1600, "max": 27, "label_w": 420, "rh": 80, "gap": 36, "rows": [
        {"label": "121 objects", "value": 7, "text": "7 steps", "tone": "blob", "at": "This scales beautifully"},
        {"label": "1 million", "value": 20, "text": "20 steps", "tone": "tree", "at": "A million objects"},
        {"label": "100 million", "value": 27, "text": "27 steps", "tone": "commit", "at": "A hundred million"}]},
    {"type": "statement", "y": 640, "size": 48, "text": "Any object, *instantly*: no need to load the pack.", "at": "That is why git can"},
]

S["s16"] = [
    {"type": "cards", "y": 200, "h": 200, "cols": 2, "title_size": 36, "sub_size": 26, "items": [
        {"title": ".idx: sorted by name", "lines": ["name → where it starts in the pack"], "tone": "ref", "at": "The index is sorted by name"},
        {"title": ".rev: pack order", "lines": ["position in pack → entry in the .idx"], "tone": "tag", "at": "The reverse index maps"}]},
    {"type": "strip", "x": 160, "y": 520, "w": 300, "h": 90, "gap": 30, "size": 30, "tokens": ["obj @ 1204", "next @ 1248"], "tones": ["blob", "muted"],
     "label": "SIZE ON DISK = NEXT START − THIS START", "at": "work out each object's size"},
    {"type": "stat", "x": 900, "y": 500, "w": 860, "value": 44, "suffix": " bytes", "size": 110, "tone": "commit", "label": "ILLUSTRATIVE OFFSETS", "at": "the next object's start"},
]

S["s17"] = [
    {"type": "files", "x": 160, "y": 180, "w": 900, "size": 30, "rows": [
        {"name": ".git/objects/info/", "kind": "dir", "at": "Git gc writes one more"},
        {"name": "commit-graph", "depth": 1, "kind": "commit", "note": f"{F['commit_graph_kib']} KiB", "tone": "commit", "at": "called the commit graph"}]},
    {"type": "hexdump", "x": 160, "y": 360, "bytes": F["commit_graph_head"][:11], "cell": 74, "gap": 10, "size": 28, "ascii": "CGPH", "at": "called the commit graph",
     "groups": [{"from": 0, "to": 3, "label": "magic: C G P H", "tone": "commit", "at": "called the commit graph"}]},
    {"type": "table", "x": 160, "y": 540, "cols": [300, 400, 400, 500], "rh": 58, "size": 26, "header": ["commit", "tree", "parents", "generation"],
     "at": "stores every commit's parents", "rows": [{"cells": ["c40", "…", "c39", "40"], "at": "stores every commit's parents"},
                                                   {"cells": ["c39", "…", "c38", "39"], "at": "and a generation number"}]},
    {"type": "chip", "x": 1100, "y": 220, "w": 660, "h": 84, "size": 28, "text": "git log, merge-base: faster", "tone": "tree", "at": "Commands like git log"},
    {"type": "text", "x": 1100, "y": 330, "w": 660, "size": 22, "font": "mono", "color": "muted", "text": "TABLE ROWS ILLUSTRATIVE", "at": "stores every commit's parents"},
]

S["s18"] = [
    {"type": "term", "x": 160, "y": 180, "w": 900, "size": 28, "title": "after many commands", "at": "Many everyday commands",
     "lines": [{"cmd": "git gc --auto", "at": "git gc dash dash auto"}, {"print": "(nothing to do, most of the time)", "tone": "muted", "at": "does nothing unless"}]},
    {"type": "stat", "x": 160, "y": 450, "w": 800, "align": "left", "value": 6700, "size": 130, "tone": "blob", "label": "LOOSE OBJECTS · gc.auto", "at": "sixty seven hundred loose"},
    {"type": "stat", "x": 1000, "y": 450, "w": 760, "align": "left", "value": 50, "size": 130, "tone": "tree", "label": "PACKS · gc.autoPackLimit", "at": "more than fifty separate"},
    {"type": "assemble", "n": 30, "x": 1100, "y": 170, "w": 660, "h": 220, "cw": 60, "ch": 34, "pack": "Then git packs", "pack_x": 1150, "pack_y": 280, "pack_w": 560,
     "at": "Then git packs"},
]

S["s19"] = [
    {"type": "box", "x": 160, "y": 260, "w": 520, "h": 200, "title": "your repo", "sub": "has: c1 … c40", "tone": "ref", "at": "When you clone, fetch"},
    {"type": "box", "x": 1240, "y": 260, "w": 520, "h": 200, "title": "the server", "sub": "has: c1 … c45", "tone": "commit", "at": "When you clone, fetch"},
    {"type": "arrow", "x1": 700, "y1": 320, "x2": 1220, "y2": 320, "tone": "ref", "label": "I have c40", "at": "work out which objects"},
    {"type": "arrow", "x1": 1220, "y1": 420, "x2": 700, "y2": 420, "tone": "commit", "label": "a pack: c41 … c45 + deltas", "at": "the sender builds a pack"},
    {"type": "chip", "x": 160, "y": 600, "w": 1600, "h": 90, "size": 30, "text": "episode 09 · the wire", "tone": "ref", "at": "We will look at that"},
]

S["s20"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1600, "size": 26, "title": "~/elsewhere", "at": "Clone our demo",
     "lines": [{"cmd": F["partial_cmd"], "at": "Clone our demo"}, {"print": f"in-pack: {F['partial_in_pack']}   size-pack: {F['partial_kib']} KiB   promisor: {F['partial_promisor']}",
                                                               "tone": "tree", "at": "That is eighty objects"}]},
    {"type": "bars", "x": 160, "y": 400, "w": 1600, "max": int(F["in_pack"]) * 1.4, "label_w": 380, "rh": 70, "gap": 30, "rows": [
        {"label": "full clone", "value": int(F["in_pack"]), "text": f"{F['in_pack']} objects · {F['size_pack_kib']} KiB", "tone": "muted", "at": "instead of one hundred"},
        {"label": "blob:none", "value": int(F["partial_in_pack"]), "text": f"{F['partial_in_pack']} objects · {F['partial_kib']} KiB", "tone": "tree", "at": "That is eighty objects"}]},
    {"type": "chip", "x": 160, "y": 660, "w": 1600, "h": 90, "size": 30, "text": "missing blobs: fetched the first time you need them", "tone": "ref", "at": "fetches each one the first"},
]

S["s21"] = [
    dict(BRANCH, mode="end", at=0.3, fill_at="So, loose objects", fill_every=0.55, merge_at="Next time, episode three", next_at="the index, the staging area"),
]

for sid in S:
    pass
epkit.write(EP, S)
