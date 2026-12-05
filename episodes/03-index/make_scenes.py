#!/usr/bin/env python3
"""Writes scenes/*.json for episode 03 from demo/out/ep03.json. Run after demo/ep03.py, then tools/build.py."""
import json
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import epkit  # noqa: E402

F = json.loads((EP / "../../demo/out/ep03.json").read_text())
SER = json.loads((EP / "../../design/branch-merge/facts.json").read_text())   # the series as a real git history
BRANCH = {"type": "branchline", "num": "03", "branch": "ep/03-the-index", "commits": SER["c3"], "merge_hash": SER["main3"], "labels": [0, 2, 5, 10, 14, 18]}
S = {}
COLS = [{"title": "HEAD", "tone": "commit", "w": 440}, {"title": "index", "tone": "tree", "w": 440}, {"title": "working tree", "tone": "blob", "w": 440}]
H, I, W = F["head_blob"], F["index_blob"], F["wt_blob"]


def trees(at, cells, rows=("greet.py",), y=180, out=None, **kw):
    return {"type": "matrix", "x": 160, "y": y, "label_w": 280, "rh": 96, "size": 28, "cols": [dict(c, at=at) for c in COLS],
            "rows": list(rows), "cells": cells, "at": at, **({"out": out} if out else {}), **kw}


S["s01"] = [
    {"type": "statement", "y": 230, "size": 130, "text": "How Git *Works*", "at": 0.2, "out": "So far we have met"},
    {"type": "strip", "x": 400, "y": 300, "w": 260, "h": 90, "gap": 30, "size": 32, "tokens": ["blob", "tree", "commit", "pack"],
     "tones": ["blob", "tree", "commit", "ref"], "label": "EPISODES 01 + 02 · THE OBJECT STORE", "at": "So far we have met", "out": "But you never write"},
    {"type": "statement", "y": 250, "size": 70, "text": "Between your files and your commit…", "at": "Between your files", "out": "This is episode three"},
    dict(BRANCH, mode="start", at="This is episode three", branch_at="the index, also called"),

]

S["s02"] = [
    trees("git is juggling three", [[[{"text": H, "at": "HEAD is the last commit"}], [{"text": H, "at": "And in between sits"}], [{"text": H, "at": "The working tree is"}]]]),
    {"type": "text", "x": 440, "y": 380, "w": 400, "align": "center", "size": 24, "color": "commit", "text": "the last commit", "at": "HEAD is the last commit"},
    {"type": "text", "x": 880, "y": 380, "w": 400, "align": "center", "size": 24, "color": "tree", "text": "your next commit, in progress", "at": "the snapshot you are preparing"},
    {"type": "text", "x": 1320, "y": 380, "w": 400, "align": "center", "size": 24, "color": "blob", "text": "files on your disk", "at": "The working tree is"},
    {"type": "chip", "x": 160, "y": 560, "w": 1600, "h": 90, "size": 32, "text": f"right after a commit: all three = {H}", "tone": "ink", "at": "Right after a commit"},
]

S["s03"] = [
    trees(0.3, [[[{"text": H}], [{"text": H}], [{"text": H}, {"text": W, "tone": "blob", "at": "Only the working tree changes"}]]]),
    {"type": "code", "x": 160, "y": 420, "w": 900, "size": 26, "lang": "python", "source": "greet.py (working tree)", "at": "Now edit greet dot py",
     "code": "def greet(name):\n    return 'Hello, ' + name", "hl": [{"lines": [2, 2], "at": "capitalise hello", "tone": "blob"}]},
    {"type": "term", "x": 1120, "y": 420, "w": 640, "size": 30, "title": "~/greet", "at": "Git status shows",
     "lines": [{"cmd": "git status --short", "at": "Git status shows"}, {"print": F["status_modified"], "tone": "blob", "at": "a space and then an M"}]},
    {"type": "chip", "x": 1120, "y": 640, "w": 300, "h": 76, "size": 24, "text": "col 1: index", "tone": "tree", "at": "the first column is about"},
    {"type": "chip", "x": 1460, "y": 640, "w": 300, "h": 76, "size": 24, "text": "col 2: work tree", "tone": "blob", "at": "the second column is about"},
]

S["s04"] = [
    trees(0.3, [[[{"text": H}], [{"text": H}, {"text": I, "tone": "tree", "at": "Then it updates the index"}], [{"text": W}]]]),
    {"type": "term", "x": 160, "y": 420, "w": 760, "size": 28, "title": "~/greet", "at": "Run git add",
     "lines": [{"cmd": "git add greet.py", "at": "Run git add"}, {"cmd": "git status --short", "at": "Status now shows"},
               {"print": F["status_staged"], "tone": "tree", "at": "M and then a space"}]},
    {"type": "object", "x": 1000, "y": 420, "w": 760, "kind": "blob", "title": f"{I} · written now", "lines": ["    return 'Hello, ' + name"], "size": 26,
     "at": "writes it into the object store", "motion": "pop"},
    {"type": "statement", "x": 160, "y": 700, "w": 1600, "size": 40, "align": "left", "text": "Staging = write a blob, *point the index at it*.", "at": "That is all staging is"},
]

S["s05"] = [
    trees(0.3, [[[{"text": H}], [{"text": I, "tone": "tree"}], [{"text": I, "tone": "blob"}, {"text": F["wt_blob"], "tone": "blob", "at": "and now all three trees disagree"}]]]),
    {"type": "list", "x": 160, "y": 420, "w": 1000, "size": 26, "items": [
        {"text": F["v1_line"], "tone": "commit", "mark": "HEAD ", "at": "HEAD has the original"},
        {"text": F["v2_line"], "tone": "tree", "mark": "index", "at": "the index has the staged"},
        {"text": F["v3_line"], "tone": "blob", "mark": "work ", "at": "the working tree has the newest"}]},
    {"type": "term", "x": 1120, "y": 400, "w": 640, "size": 22, "title": "git status", "at": "Status shows M M",
     "lines": [{"cmd": "git status", "at": "Status shows M M"}, {"print": F["status_long"], "at": "and the long form lists"}]},
    {"type": "chip", "x": 160, "y": 700, "w": 900, "h": 84, "size": 28, "text": "commit now → you get the *index* version", "tone": "tree", "at": "If you commit now"},
]

S["s06"] = [
    {"type": "split", "y": 190, "h": 330, "at": "That explains git's two diffs",
     "left": {"title": "git diff", "lines": ["index → working tree", "", *F["diff_wt"].splitlines()], "tone": "blob", "at": "Plain git diff compares"},
     "right": {"title": "git diff --cached", "lines": ["HEAD → index", "", *F["diff_cached"].splitlines()], "tone": "tree", "at": "Git diff dash dash cached"}},
    {"type": "strip", "x": 160, "y": 640, "w": 500, "h": 90, "gap": 50, "size": 30, "tokens": ["not staged yet", "in the next commit"], "tones": ["blob", "tree"],
     "at": "what you have changed but", "stagger": 1.5},
    {"type": "statement", "x": 1260, "y": 650, "w": 500, "align": "left", "size": 34, "text": "Same file,\n*two questions*.", "at": "Same file, two different"},
]

S["s07"] = [
    {"type": "files", "x": 160, "y": 160, "w": 800, "size": 30, "rows": [{"name": ".git/index", "kind": "tree", "note": f"{F['index_bytes']} bytes", "tone": "tree",
                                                                            "at": "a single binary file"}]},
    {"type": "hexdump", "x": 160, "y": 270, "bytes": F["index_head_hex"], "cell": 86, "gap": 12, "size": 32, "ascii": "DIRC · 2 · 2", "ascii_at": "the number of entries",
     "at": "It starts with four letters", "groups": [
        {"from": 0, "to": 3, "label": "D I R C = directory cache", "tone": "tree", "at": "It starts with four letters"},
        {"from": 4, "to": 7, "label": "version 2", "tone": "ref", "at": "Then a version number"},
        {"from": 8, "to": 11, "label": "2 entries", "tone": "blob", "at": "the number of entries"}]},
    {"type": "flow", "x": 160, "y": 560, "w": 1600, "h": 130, "title_size": 30, "sub_size": 22, "items": [
        {"title": "header", "sub": "12 bytes", "tone": "tree", "at": "It starts with four letters"},
        {"title": "entries", "sub": "README.md, greet.py · sorted", "tone": "blob", "at": "After that come the entries"},
        {"title": "checksum", "sub": "SHA-1 of it all", "tone": "commit", "at": "a checksum at the end"}]},
]

S["s08"] = [
    {"type": "term", "x": 160, "y": 180, "w": 1600, "size": 30, "title": "~/greet", "at": "Git ls-files dash dash",
     "lines": [{"cmd": "git ls-files --stage", "at": "Git ls-files dash dash"}, {"print": F["ls_stage"], "at": "prints the entries"}]},
    {"type": "strip", "x": 160, "y": 470, "w": 360, "h": 80, "gap": 26, "size": 28, "tokens": ["mode", "blob hash", "stage", "path"],
     "tones": ["ref", "blob", "commit", "ink"], "at": "Each one has a mode", "stagger": 0.35},
    {"type": "split", "y": 600, "h": 200, "at": "it is almost a tree",
     "left": {"title": "index", "lines": ["flat: every path, in one list"], "tone": "tree", "at": "it is almost a tree"},
     "right": {"title": "tree objects", "lines": ["nested: one per folder"], "tone": "commit", "at": "When you commit"}},
]

dbg = F["ls_debug"].splitlines()
S["s09"] = [
    {"type": "term", "x": 160, "y": 170, "w": 900, "size": 28, "title": "~/greet", "at": "Git ls-files dash dash debug",
     "lines": [{"cmd": "git ls-files --debug greet.py", "at": "Git ls-files dash dash debug"}, {"print": F["ls_debug"], "at": "shows them"}]},
    {"type": "text", "x": 160, "y": 612, "w": 900, "size": 22, "font": "mono", "color": "muted", "text": "REAL VALUES FROM THE DEMO MACHINE", "at": "shows them"},
    {"type": "flow", "x": 160, "y": 660, "w": 1600, "h": 140, "title_size": 30, "sub_size": 22, "items": [
        {"title": "stat() the file", "sub": "ask the OS: time, size, inode", "tone": "ref", "at": "Instead git asks the operating"},
        {"title": "same as index?", "sub": "compare stored details", "tone": "tree", "at": "if they match what the index"},
        {"title": "skip it", "sub": "no read, no hash", "tone": "blob", "at": "without reading a byte"}]},
    {"type": "statement", "x": 1120, "y": 230, "w": 640, "align": "left", "size": 52, "text": "Fast status:\n*don't read*\nwhat didn't change.", "at": "This is the secret"},
]

S["s10"] = [
    {"type": "bgword", "text": "racy git", "y": 620},
    {"type": "dag", "r": 22, "nodes": [
        {"id": "a", "x": 360, "y": 330, "label": "12:00:00.4", "sub": "git writes the index", "tone": "tree", "at": "If you edit a file"},
        {"id": "b", "x": 900, "y": 330, "label": "12:00:00.7", "sub": "you save the file", "tone": "commit", "parents": ["a"], "at": "in the very same instant"},
        {"id": "c", "x": 1440, "y": 330, "label": "same second", "sub": "timestamps match?!", "tone": "commit", "parents": ["b"], "at": "the timestamp can match"}]},
    {"type": "text", "x": 160, "y": 200, "w": 1600, "align": "center", "size": 24, "font": "mono", "color": "muted", "text": "ILLUSTRATIVE TIMES · 1-SECOND TIMESTAMP PRECISION",
     "at": "Timestamps have limited precision"},
    {"type": "cards", "y": 560, "h": 170, "cols": 2, "title_size": 32, "sub_size": 26, "items": [
        {"title": "suspicious entry", "lines": ["timestamp not clearly older than .git/index"], "tone": "commit", "at": "Any entry whose timestamp"},
        {"title": "→ compare content", "lines": ["correctness first, speed second"], "tone": "tree", "at": "its content is actually compared"}]},
]

S["s11"] = [
    trees(0.3, [[[{"text": H}], [{"text": I, "tone": "tree"}], [{"text": W, "tone": "blob"}]]], rows=("greet.py",)),
    {"type": "arrow", "x1": 660, "y1": 430, "x2": 1070, "y2": 430, "tone": "tree", "label": "1 · changes to be committed", "at": "First it compares the HEAD"},
    {"type": "arrow", "x1": 1100, "y1": 520, "x2": 1510, "y2": 520, "tone": "blob", "label": "2 · changes not staged", "at": "Then it compares the index"},
    {"type": "chip", "x": 1120, "y": 620, "w": 640, "h": 84, "size": 28, "text": "3 · untracked: not in the index", "tone": "muted", "at": "Finally it lists files"},
    {"type": "files", "x": 160, "y": 600, "w": 800, "size": 28, "rows": [
        {"name": "greet.py", "kind": "blob", "note": "MM", "tone": "blob", "at": "First it compares the HEAD"},
        {"name": "scratch.txt", "kind": "file", "note": "?? untracked", "tone": "muted", "at": "Finally it lists files"}]},
    {"type": "text", "x": 160, "y": 720, "w": 800, "size": 22, "font": "mono", "color": "muted", "text": "scratch.txt: ILLUSTRATIVE", "at": "Finally it lists files"},
]

S["s12"] = [
    {"type": "flow", "x": 160, "y": 200, "w": 1600, "h": 150, "title_size": 32, "sub_size": 24, "items": [
        {"title": "index", "sub": "flat list of paths", "tone": "tree", "at": "It takes the index"},
        {"title": "git write-tree", "sub": "→ nested tree objects", "tone": "tree", "at": "the plumbing command git write-tree"},
        {"title": "git commit-tree", "sub": "parent = HEAD", "tone": "commit", "at": "It wraps the top tree"},
        {"title": "move the branch", "sub": "refs/heads/main", "tone": "ref", "at": "and moves your branch"}]},
    {"type": "box", "x": 560, "y": 470, "w": 800, "h": 170, "title": "working tree", "sub": "never read by git commit", "tone": "muted", "at": "Notice what it does not do"},
    {"type": "marker", "x": 540, "y": 450, "w": 840, "h": 210, "style": "circle", "tone": "commit", "at": "it never looks at your"},
    {"type": "statement", "y": 720, "size": 40, "text": "Forgot to stage it? Then it's *not in the commit*.", "at": "That is why a change"},
]

S["s13"] = [
    {"type": "term", "x": 160, "y": 160, "w": 1000, "size": 21, "title": "~/notes · git add -p", "at": "Git add dash p walks",
     "lines": [{"cmd": "git add -p", "at": "Git add dash p walks"},
               {"print": "@@ -1,5 +1,5 @@\n-line 2\n+line 2, fixed typo", "tone": "tree", "at": "a typo fix near the top"},
               {"print": "(1/2) Stage this hunk [y,n,q,a,d,…]? y", "tone": "ink", "at": "Answer yes to the first"},
               {"print": "@@ -15,6 +15,6 @@\n-line 18\n+line 18, half-finished idea", "tone": "commit", "at": "a half finished idea"},
               {"print": "(2/2) Stage this hunk [y,n,q,a,d,…]? n", "tone": "ink", "at": "and no to the second"}]},
    {"type": "matrix", "x": 1200, "y": 160, "label_w": 0, "rh": 96, "size": 24, "at": "The index now holds",
     "cols": [{"title": "index", "tone": "tree", "w": 560, "at": "The index now holds"}], "rows": ["", ""],
     "cells": [[[{"text": "line 2, fixed typo", "tone": "tree", "at": "The index now holds"}]], [[{"text": "line 18 (unchanged)", "tone": "muted", "at": "The index now holds"}]]]},
    {"type": "matrix", "x": 1200, "y": 440, "label_w": 0, "rh": 96, "size": 24, "at": "the idea stays in",
     "cols": [{"title": "working tree", "tone": "blob", "w": 560, "at": "the idea stays in"}], "rows": ["", ""],
     "cells": [[[{"text": "line 2, fixed typo", "tone": "blob", "at": "the idea stays in"}]], [[{"text": "line 18, half-finished idea", "tone": "commit", "at": "the idea stays in"}]]]},
    {"type": "chip", "x": 160, "y": 740, "w": 1000, "h": 76, "size": 28, "text": f"git status --short → {F['addp_status']}", "tone": "tree", "at": "your next commit is clean"},
]

S["s14"] = [
    trees(0.3, [[[{"text": "v1"}], [{"text": "v2", "tone": "tree"}, {"text": "v1", "tone": "tree", "at": "copies the version from HEAD"}], [{"text": "v2", "tone": "blob"}]]], rows=("app.py",)),
    {"type": "term", "x": 160, "y": 440, "w": 1600, "size": 30, "title": "~/app", "at": "Git restore dash dash staged",
     "lines": [{"print": f"$ git status --short\n{F['restore_before']}", "at": "Git restore dash dash staged"},
               {"cmd": "git restore --staged app.py", "at": "copies the version from HEAD"},
               {"print": f"$ git status --short\n{F['restore_after']}", "tone": "blob", "at": "The status goes from"}]},
    {"type": "statement", "y": 760, "size": 40, "text": "Nothing lost: just *no longer staged*.", "at": "Nothing is lost"},
]

S["s15"] = [
    {"type": "bgword", "text": "git reset", "y": 640},
    {"type": "matrix", "x": 160, "y": 180, "label_w": 360, "rh": 110, "size": 30, "at": "Reset moves your branch",
     "cols": [{"title": "HEAD / branch", "tone": "commit", "w": 420}, {"title": "index", "tone": "tree", "w": 420}, {"title": "working tree", "tone": "blob", "w": 420}],
     "rows": ["--soft", "--mixed", "--hard"],
     "cells": [[[{"text": "moves", "tone": "commit", "at": "Dash dash soft moves"}], [{"text": "kept", "tone": "muted", "at": "Dash dash soft moves"}], [{"text": "kept", "tone": "muted", "at": "Dash dash soft moves"}]],
               [[{"text": "moves", "tone": "commit", "at": "Dash dash mixed"}], [{"text": "reset", "tone": "tree", "at": "also resets the index"}], [{"text": "kept", "tone": "muted", "at": "also resets the index"}]],
               [[{"text": "moves", "tone": "commit", "at": "Dash dash hard"}], [{"text": "reset", "tone": "tree", "at": "Dash dash hard"}], [{"text": "overwritten", "tone": "red", "at": "also overwrites the working"}]]]},
    {"type": "statement", "y": 690, "size": 40, "text": "One rule: *how far down* the three trees it reaches.", "at": "Three modes, one rule"},
]

for mode, cue1, cue2, idx_t, wt_t in (("soft", "The log now ends", "so status shows it as staged", "tree", "blob"),
                                     ("mixed", "The branch moves back", "status shows it as modified", "tree", "blob"),
                                     ("hard", "Branch, index and working tree", "status is clean", "tree", "blob")):
    sid = {"soft": "s16", "mixed": "s17", "hard": "s18"}[mode]
    after_idx = "v2" if "v2" in F[f"reset_{mode}_index"] else "v1"
    after_wt = "v2" if "v2" in F[f"reset_{mode}_file"] else "v1"
    S[sid] = [
        {"type": "dag", "r": 26, "nodes": [
            {"id": "a", "x": 360, "y": 250, "label": F["reset_v1"], "sub": "v1", "at": 0.3},
            {"id": "b", "x": 700, "y": 250, "label": F[f"reset_{mode}_before"].split()[0], "sub": "v2", "parents": ["a"], "at": 0.3,
             "dim": cue1}],
         "refs": [{"name": "main", "node": "b", "at": 0.4, "moves": [{"node": "a", "at": cue1}]}]},
        {"type": "matrix", "x": 880, "y": 160, "label_w": 150, "rh": 96, "size": 28, "at": 0.3,
         "cols": [{"title": "HEAD", "tone": "commit", "w": 250}, {"title": "index", "tone": "tree", "w": 250}, {"title": "work", "tone": "blob", "w": 250}],
         "rows": ["app.py"],
         "cells": [[[{"text": "v2"}, {"text": "v1", "tone": "commit", "at": cue1}],
                    [{"text": "v2"}] + ([{"text": "v1", "tone": idx_t, "at": cue1, }] if after_idx == "v1" else []),
                    [{"text": "v2"}] + ([{"text": "v1", "tone": wt_t, "at": cue1}] if after_wt == "v1" else [])]]},
        {"type": "term", "x": 160, "y": 450, "w": 1600, "size": 28, "title": f"~/reset-{mode}", "at": cue1,
         "lines": [{"cmd": f"git reset --{mode} HEAD~1", "at": cue1},
                   {"cmd": "git log --oneline", "at": cue1, "delay": 0.9}, {"print": F[f"reset_{mode}_log"], "at": cue1, "delay": 1.4},
                   {"cmd": "git status --short", "at": cue2}, {"print": F[f"reset_{mode}_status"], "tone": {"soft": "tree", "mixed": "blob", "hard": "muted"}[mode], "at": cue2, "delay": 0.4}]},
    ]
S["s16"].append({"type": "chip", "x": 160, "y": 770, "w": 1600, "h": 70, "size": 26, "text": "squash or redo your last commit", "tone": "tree", "at": "This is the classic way"})
S["s17"].append({"type": "chip", "x": 160, "y": 770, "w": 1600, "h": 70, "size": 26, "text": "your work is safe, just unstaged", "tone": "blob", "at": "Your work is safe"})
S["s18"].append({"type": "chip", "x": 160, "y": 770, "w": 1600, "h": 70, "size": 26, "text": "the commit v2 isn't gone: episode 04", "tone": "ref", "at": "The commit v two itself"})

S["s19"] = [
    {"type": "term", "x": 160, "y": 160, "w": 1600, "size": 25, "title": "~/colors", "at": "During a merge conflict",
     "lines": [{"cmd": "git merge theirs", "at": "During a merge conflict"}, {"print": F["merge_out"], "tone": "commit", "at": "During a merge conflict", "delay": 0.6},
               {"cmd": "git ls-files --stage", "at": "the index holds three versions"}, {"print": F["conflict_stage"], "at": "the index holds three versions", "delay": 0.5}]},
    {"type": "strip", "x": 160, "y": 560, "w": 500, "h": 90, "gap": 50, "size": 28, "tokens": ["1 · common ancestor", "2 · ours", "3 · theirs"],
     "tones": ["muted", "ref", "commit"], "at": "stage one is the common", "stagger": 1.2},
    {"type": "chip", "x": 160, "y": 700, "w": 760, "h": 80, "size": 28, "text": f"git status --short → {F['conflict_status']}", "tone": "commit", "at": "Status shows U U"},
    {"type": "chip", "x": 1000, "y": 700, "w": 760, "h": 80, "size": 28, "text": "resolve + git add → one entry, stage 0", "tone": "tree", "at": "When you resolve the conflict"},
]

S["s20"] = [
    dict(BRANCH, mode="end", at=0.3, fill_at="So the index is not", fill_every=0.55, merge_at="Next time, episode four", next_at="refs, HEAD and the reflog"),
]

epkit.write(EP, S)
