#!/usr/bin/env python3
"""Writes scenes/s09.json from the real object directories in demo/out/ep01.json (re-run after demo/ep01.py)."""
import json
from pathlib import Path
EP = Path(__file__).resolve().parent
F = json.loads((EP / "../../demo/out/ep01.json").read_text())
used = set(F["object_dirs"].split())
els = [{"type": "bgword", "text": "00 … ff", "x": 900, "y": 560, "size": 300}]
for r in range(16):
    toks = [f"{r:x}{c:x}" for c in range(16)]
    els.append({"type": "strip", "x": 160, "y": 170 + r * 42, "w": 40, "h": 36, "gap": 5, "size": 16, "tokens": toks,
                "tones": ["blob" if t in used else "muted" for t in toks], "at": "two hundred fifty six", "delay": 0.04 * r, "stagger": 0.01})
els += [
    {"type": "statement", "x": 960, "y": 200, "w": 800, "align": "left", "size": 52, "text": "Millions of files in\none folder? *Slow.*", "at": "many filesystems slow"},
    {"type": "stat", "x": 960, "y": 400, "w": 800, "align": "left", "value": 256, "size": 120, "tone": "ref", "label": "SUBDIRECTORIES · 16 × 16", "at": "Two hex characters"},
    {"type": "stat", "x": 960, "y": 610, "w": 800, "align": "left", "value": int(F["object_dir_count"]), "size": 90, "tone": "blob", "label": "USED BY OUR DEMO REPO", "at": "Our little demo"},
]
(EP / "scenes" / "s09.json").write_text(json.dumps({"els": els}, indent=1, ensure_ascii=False))
print("wrote s09 with", len(used), "used directories")
