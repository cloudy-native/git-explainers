#!/usr/bin/env python3
"""Writes scenes/*.json for episode 05 from demo/out/ep05.json. Run after demo/ep05.py, then tools/build.py."""
import json
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import epkit  # noqa: E402

F = json.loads((EP / "../../demo/out/ep05.json").read_text())
SER = json.loads((EP / "../../design/branch-merge/facts.json").read_text())   # the series as a real git history
BRANCH = {"type": "branchline", "num": "05", "branch": "ep/05-diff", "commits": SER["c5"], "merge_hash": SER["main5"], "labels": [0, 3, 8, 12, 15, 18]}
S = {}
A, B = F["my_a"], F["my_b"]
PATH = F["my_path"]


def tone_of(line):
    return "ref" if line.startswith("@@") else "green" if line.startswith("+") else "red" if line.startswith("-") else "ink"


def diff_lines(text, at, step=0.05, hl=None):
    """Unified diff output as term print lines, coloured: @@ blue, + green, - red."""
    out = []
    for k, l in enumerate(text.splitlines()):
        ln = {"print": l, "tone": tone_of(l), "at": at, "delay": round(step * k, 2)}
        if hl and hl(k, l):
            ln["hl"] = hl(k, l)
        out.append(ln)
    return out


def graph(at, **kw):
    return dict({"type": "editgraph", "x": 760, "y": 290, "cell": 84, "a": A, "b": B, "at": at}, **kw)


# the edit script along Myers' path
script, dels, ins, keep = [], 0, 0, 0
for (x, y), (x2, y2) in zip(PATH, PATH[1:]):
    if x2 > x and y2 > y:
        script.append(" " + A[x]); keep += 1
    elif x2 > x:
        script.append("-" + A[x]); dels += 1
    else:
        script.append("+" + B[y]); ins += 1

S["s01"] = [
    {"type": "statement", "y": 230, "size": 130, "text": "How Git *Works*", "at": 0.2, "out": "So far we have seen"},
    {"type": "strip", "x": 300, "y": 300, "w": 300, "h": 90, "gap": 30, "size": 32, "tokens": ["objects", "packs", "index", "refs"],
     "tones": ["blob", "ref", "tree", "tag"], "label": "EPISODES 01 – 04", "at": "So far we have seen", "out": "Yet the command you"},
    {"type": "term", "x": 460, "y": 230, "w": 1000, "size": 30, "title": "~/app", "at": "Yet the command you", "out": "This is episode five",
     "lines": [{"cmd": "git diff", "at": "Yet the command you"}] + diff_lines(F["diff_greet_body"], "line by line, in red", 0.12)},
    dict(BRANCH, mode="start", at="This is episode five", branch_at="how git calculates a diff"),
]

S["s02"] = [
    {"type": "object", "x": 160, "y": 170, "w": 780, "kind": "blob", "title": "greet.py · commit 1", "hash": F["blob_old"], "short": 7,
     "lines": F["show_blob_old"].splitlines(), "size": 24, "at": "Ask git for each version"},
    {"type": "object", "x": 980, "y": 170, "w": 780, "kind": "blob", "title": "greet.py · commit 2", "hash": F["blob_new"], "short": 7,
     "lines": F["show_blob_new"].splitlines(), "size": 24, "at": "two complete blobs", "delay": 0.3},
    {"type": "chip", "x": 560, "y": 560, "w": 800, "h": 80, "size": 30, "text": "stored: no “line two changed” anywhere", "tone": "muted",
     "at": "Nowhere in the repository", "strike": False},
    {"type": "term", "x": 160, "y": 560, "w": 1600, "size": 26, "title": "~/app", "at": "takes the two versions",
     "lines": [{"cmd": "git diff HEAD~1 HEAD", "at": "takes the two versions"}] + diff_lines(F["diff_greet_body"], "works out the difference", 0.08)},
    {"type": "clear", "at": "A diff is not data"},
    {"type": "statement", "y": 380, "size": 68, "text": "A diff is an *answer*, not data.", "at": "A diff is not data"},
]
S["s02"][2]["out"] = "takes the two versions"

S["s03"] = [
    {"type": "strip", "x": 360, "y": 230, "w": 120, "h": 90, "gap": 20, "size": 40, "tokens": list(A), "tones": ["commit"] * 7,
     "label": "OLD FILE (A)", "at": "The old file is"},
    {"type": "strip", "x": 360, "y": 420, "w": 120, "h": 90, "gap": 20, "size": 40, "tokens": list(B), "tones": ["tree"] * 6,
     "label": "NEW FILE (B)", "at": "The new one is"},
    {"type": "flow", "x": 160, "y": 590, "w": 1100, "h": 110, "gap": 40, "title_size": 30, "sub_size": 22, "items": [
        {"title": "keep", "sub": "a line both have", "tone": "green", "at": "which lines to keep"},
        {"title": "delete", "sub": "an old line", "tone": "red", "at": "which to delete"},
        {"title": "insert", "sub": "a new line", "tone": "ref", "at": "which to insert"}]},
    {"type": "chip", "x": 1320, "y": 590, "w": 440, "h": 110, "size": 30, "text": "shortest = keep the most", "tone": "blob", "at": "keeping the most lines"},
    {"type": "strip", "x": 360, "y": 760, "w": 120, "h": 70, "gap": 20, "size": 34, "tokens": list(F["my_lcs"]), "tones": ["green"] * 4,
     "label": f"LONGEST SHARED, IN ORDER · {F['my_lcs_len']} KEPT", "at": "C A B A"},
]

S["s04"] = [
    {"type": "chip", "x": 160, "y": 170, "w": 380, "h": 64, "size": 26, "text": "Eugene Myers, 1986", "tone": "ref", "at": "In nineteen eighty six"},
    graph("Put the old file along", diag_at="Wherever the two letters match"),
    {"type": "list", "x": 1430, "y": 330, "w": 340, "size": 30, "gap": 80, "items": [
        {"mark": "→", "text": "delete", "tone": "red", "at": "A step right deletes"},
        {"mark": "↓", "text": "insert", "tone": "ref", "at": "A step down inserts"},
        {"mark": "↘", "text": "keep (free)", "tone": "green", "at": "a diagonal costs nothing"}]},
    {"type": "marker", "x": 724, "y": 254, "w": 72, "h": 72, "style": "circle", "tone": "commit", "at": "Start in the top left"},
    {"type": "marker", "x": 1312, "y": 758, "w": 72, "h": 72, "style": "circle", "tone": "green", "at": "Reach the bottom right"},
]

fr = F["my_frontier"]
cues5 = ["With zero edits", "Then with one", "then two", "Round after round", "the frontier spreads", "touches the corner"]
S["s05"] = [
    graph(0.3, diag_at=0.6, fronts=[{"pts": [[x, y] for k, x, y in fr[d]], "label": f"D={d}", "tone": "green" if d == len(fr) - 1 else "blob",
                                      "at": cues5[d]} for d in range(len(fr))]),
    {"type": "list", "x": 1430, "y": 300, "w": 340, "size": 26, "gap": 76, "items": [
        {"mark": "1", "text": "one step → or ↓", "tone": "blob", "at": "try one step right"},
        {"mark": "2", "text": "slide every diagonal", "tone": "green", "at": "slide down every diagonal"},
        {"mark": "3", "text": "keep the furthest", "tone": "ref", "at": "Keep only the point"}]},
    {"type": "stat", "x": 160, "y": 330, "w": 380, "value": int(F["my_d"]), "decimals": 0, "label": "EDITS (D)", "tone": "green", "size": 120,
     "at": "For our letters that is"},
]

S["s06"] = [
    graph(0.3, diag_at=0.5, path=PATH, path_at="there is the path", path_dur=3.2),
    {"type": "cards", "x": 1430, "w": 340, "y": 300, "h": 110, "cols": 1, "gap": 20, "title_size": 30, "sub_size": 22, "items": [
        {"title": f"{dels} deleted", "lines": ["steps right"], "tone": "red", "at": "Two deletions"},
        {"title": f"{ins} inserted", "lines": ["steps down"], "tone": "ref", "at": "an insertion"},
        {"title": f"{keep} kept", "lines": ["snakes, for free"], "tone": "green", "at": "Myers called those diagonal"}]},
    {"type": "chip", "x": 160, "y": 170, "w": 520, "h": 90, "size": 26, "text": "work grows with the *change*, not the file", "tone": "blob",
     "at": "The work grows with"},
]

S["s07"] = [
    {"type": "term", "x": 160, "y": 170, "w": 900, "size": 28, "title": "~/letters", "at": "give the same two files",
     "lines": [{"cmd": "git diff --no-index a.txt b.txt", "at": "give the same two files"}]
              + diff_lines(F["my_git_hunk"], "The result has five", 0.1)},
    {"type": "term", "x": 1120, "y": 170, "w": 640, "size": 28, "title": "the path we traced", "prompt": "# ", "at": "not quite the same script",
     "lines": [{"cmd": "Myers, by hand", "at": "not quite the same script"}] + [{"print": s, "tone": tone_of(s), "at": "not quite the same script",
                                                                           "delay": 0.1 * k} for k, s in enumerate(script)]},
    {"type": "strip", "x": 160, "y": 760, "w": 420, "h": 70, "gap": 30, "size": 28,
     "tokens": [f"git: {F['my_git_changes']} edits", f"Myers: {F['my_d']} edits"], "tones": ["green", "green"], "at": "exactly as Myers predicts"},
    {"type": "chip", "x": 1080, "y": 760, "w": 680, "h": 70, "size": 26, "text": "equally short, *different* script", "tone": "blob", "at": "When several edit scripts"},
]

hc = F["hunk_cli"].splitlines()
S["s08"] = [
    {"type": "chip", "x": 160, "y": 170, "w": 300, "h": 70, "size": 30, "text": hc[0].split()[1], "tone": "red", "at": "minus thirteen comma seven"},
    {"type": "chip", "x": 490, "y": 170, "w": 300, "h": 70, "size": 30, "text": hc[0].split()[2], "tone": "green", "at": "plus thirteen comma seven"},
    {"type": "text", "x": 820, "y": 178, "w": 940, "size": 26, "font": "mono", "color": "muted", "text": "7 lines from line 13, old · 7 lines from line 13, new",
     "at": "seven lines starting at"},
    {"type": "term", "x": 160, "y": 290, "w": 1600, "size": 28, "title": "~/app · git diff cli.py", "at": "Each block of changes",
     "lines": diff_lines(F["hunk_cli"], "Each block of changes", 0.06,
                         hl=lambda k, l: [{"at": "three unchanged lines", "tone": "muted"}] if l.startswith(" ") else None)},
    {"type": "marker", "x": 480, "y": 350, "w": 300, "h": 60, "style": "underline", "tone": "ref", "at": "git adds the nearest line"},
]


def halves(text, cue, step=0.04, size=18, y=180, title="frob.c"):
    ls = text.splitlines()
    h = (len(ls) + 1) // 2
    return [{"type": "term", "x": 160 + 820 * k, "y": y, "w": 780, "size": size, "title": f"{title} ({k + 1}/2)", "at": cue,
             "lines": diff_lines("\n".join(part), cue, step)} for k, part in enumerate((ls[:h], ls[h:]))]


S["s09"] = halves(F["c_myers"], "Ask for the plain Myers") + [
    {"type": "chip", "x": 160, "y": 130, "w": 560, "h": 44, "size": 22, "text": "git diff --diff-algorithm=myers", "tone": "muted", "at": "Ask for the plain Myers"},
    {"type": "chip", "x": 160, "y": 790, "w": 520, "h": 64, "size": 28, "text": f"{F['c_myers_changes']} changed lines", "tone": "commit", "at": "Twenty one changed lines"},
    {"type": "chip", "x": 720, "y": 790, "w": 1040, "h": 64, "size": 28, "text": "minimal, but it shuffles two functions together", "tone": "red",
     "at": "Technically minimal"},
]

ol, nl = F["c_old"].splitlines(), F["c_new"].splitlines()
common = {"{", "}", "", "    {", "    }"}
S["s10"] = [
    {"type": "linelinks", "x": 160, "y": 200, "w": 620, "gap": 320, "size": 17, "lh": 1.4, "left": ol, "right": nl,
     "titles": ["OLD frob.c", "NEW frob.c"], "at": "suggested a different starting point",
     "marks": [{"side": "left", "lines": [k + 1 for k, l in enumerate(ol) if l in common], "tone": "muted", "at": "like braces at first", "out": "Look only for lines"},
               {"side": "right", "lines": [k + 1 for k, l in enumerate(nl) if l in common], "tone": "muted", "at": "like braces at first", "out": "Look only for lines"},
               {"side": "left", "lines": [i for i, j in F["c_unique_pairs"]], "tone": "blob", "at": "appear exactly once"},
               {"side": "right", "lines": [j for i, j in F["c_unique_pairs"]], "tone": "blob", "at": "exactly once in the new"}],
     "links": [{"pairs": F["c_unique_pairs"], "tone": "blob", "at": "Here there are eight", "opacity": 0.6, "stroke": 3, "out": "seven anchors"},
               {"pairs": F["c_anchor_pairs"], "tone": "tree", "at": "seven anchors", "stroke": 5}]},
    {"type": "chip", "x": 1440, "y": 140, "w": 320, "h": 50, "size": 22, "text": "Bram Cohen", "tone": "ref", "at": "Bram Cohen"},
    {"type": "chip", "x": 900, "y": 790, "w": 520, "h": 56, "size": 24, "text": f"{F['c_unique_count']} unique → {len(F['c_anchors'])} anchors in order",
     "tone": "tree", "at": "seven anchors"},
]

S["s11"] = halves(F["c_patience"], "The result tells the story", 0.03, size=18, y=170) + [
    {"type": "chip", "x": 160, "y": 790, "w": 600, "h": 64, "size": 26, "text": f"patience: {F['c_patience_changes']} · myers: {F['c_myers_changes']}",
     "tone": "commit", "at": "it is also twenty one"},
    {"type": "chip", "x": 800, "y": 790, "w": 540, "h": 64, "size": 26, "text": "both minimal", "tone": "green", "at": "Both are minimal"},
    {"type": "chip", "x": 1380, "y": 790, "w": 380, "h": 64, "size": 24, "text": "git 1.6.2: --patience", "tone": "ref", "at": "Git has offered patience"},
]

cnt = F["c_line_counts"]
S["s12"] = [
    {"type": "chip", "x": 160, "y": 160, "w": 520, "h": 60, "size": 24, "text": "JGit → git 1.7.7: --histogram", "tone": "ref", "at": "Histogram diff came from"},
    {"type": "bars", "x": 160, "y": 270, "w": 1000, "max": 6, "label_w": 380, "rh": 56, "gap": 18, "size": 26, "rows": [
        {"label": k, "value": v, "text": f"{v}×", "tone": "muted" if v > 2 else "green", "at": "counts how often each"} for k, v in cnt.items()]},
    {"type": "cards", "x": 1240, "w": 520, "y": 270, "h": 130, "cols": 1, "gap": 24, "title_size": 28, "sub_size": 22, "items": [
        {"title": "anchor on the rarest", "lines": ["even if they appear twice"], "tone": "green", "at": "anchors on the rarest"},
        {"title": "braces, blank lines", "lines": ["6× each: poor anchors"], "tone": "muted", "at": "Braces and blank lines appear"},
        {"title": "frob.c", "lines": [f"same answer as patience ({F['c_histogram_changes']} lines)"], "tone": "tree", "at": "On our C file"}]},
]

S["s13"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1040, "size": 23, "title": "~/app", "at": "four algorithms behind one",
     "lines": sum([[{"cmd": f"git diff --shortstat --diff-algorithm={a}", "at": cue},
                    {"print": F[f"c_{a}_stat"], "tone": "ink", "at": cue, "delay": 0.4}]
                   for a, cue in (("myers", "Myers is the default"), ("minimal", "Minimal is Myers"), ("patience", "Patience and histogram"),
                                  ("histogram", "Patience and histogram"))], [])
              + [{"cmd": "git config --global diff.algorithm histogram", "at": "set diff dot algorithm"}]},
    {"type": "cards", "x": 1260, "w": 500, "y": 170, "h": 120, "cols": 1, "gap": 20, "title_size": 28, "sub_size": 22, "items": [
        {"title": "myers", "lines": ["the default"], "tone": "ink", "at": "Myers is the default"},
        {"title": "minimal", "lines": ["tries harder, slower"], "tone": "blob", "at": "Minimal is Myers"},
        {"title": "patience · histogram", "lines": ["aim for readability"], "tone": "green", "at": "Patience and histogram"}]},
    {"type": "chip", "x": 1260, "y": 650, "w": 500, "h": 70, "size": 26, "text": f"all four: {F['c_myers_changes']} lines", "tone": "commit",
     "at": "All four report"},
]

sr = F["slider_raw"].splitlines()
S["s14"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1000, "size": 28, "title": "~/app · git diff --no-indent-heuristic routes.py", "at": "Here someone added a blog",
     "lines": diff_lines(F["slider_raw"], "Here someone added a blog", 0.05,
                         hl=lambda k, l: [{"at": "Without help, git puts", "tone": "red"}] if l.startswith("+") else None)},
    {"type": "cards", "x": 1220, "w": 540, "y": 230, "h": 120, "cols": 1, "gap": 24, "title_size": 28, "sub_size": 22, "items": [
        {"title": "one line earlier?", "lines": ["just as short"], "tone": "blob", "at": "start it one line earlier"},
        {"title": "one line later?", "lines": ["just as short"], "tone": "blob", "at": "or one line later"},
        {"title": "git's pick", "lines": ["starts mid-entry: “path”"], "tone": "red", "at": "beginning halfway through"}]},
]

S["s15"] = [
    {"type": "term", "x": 160, "y": 200, "w": 780, "size": 24, "title": "without the heuristic", "at": 0.3, "dim": "git slides each block",
     "lines": diff_lines(F["slider_raw"], 0.3, 0.02)},
    {"type": "term", "x": 980, "y": 200, "w": 780, "size": 24, "title": "git 2.14+ (default)", "at": "git slides each block",
     "lines": diff_lines(F["slider_indent"], "git slides each block", 0.05,
                         hl=lambda k, l: [{"at": "begins at its own opening", "tone": "green"}] if l.startswith("+") else None)},
    {"type": "chip", "x": 160, "y": 140, "w": 600, "h": 46, "size": 22, "text": "scored by indentation + blank lines", "tone": "tree", "at": "It scores every position"},
    {"type": "strip", "x": 980, "y": 720, "w": 380, "h": 64, "gap": 20, "size": 24, "tokens": ["2.11: added", "2.14: default"], "tones": ["muted", "green"],
     "at": "The heuristic arrived"},
]

S["s16"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1600, "size": 28, "title": "~/app", "at": "a normal diff deletes",
     "lines": [{"cmd": "git diff -U0 README.md", "at": "a normal diff deletes"}] + diff_lines(F["word_line"], "deletes the whole line", 0.3)},
    {"type": "term", "x": 160, "y": 470, "w": 1600, "size": 28, "title": "~/app", "at": "Ask for word diff",
     "lines": [{"cmd": "git diff --word-diff -U0 README.md", "at": "Ask for word diff"}]
              + [{"print": l, "tone": "ref" if l.startswith("@@") else "ink", "at": "runs the same machinery", "delay": 0.2 * k}
                 for k, l in enumerate(F["word_diff"].splitlines())]},
    {"type": "strip", "x": 160, "y": 740, "w": 520, "h": 64, "gap": 30, "size": 24, "tokens": ["friendly → cheerful", "the world. → anyone you name."],
     "tones": ["green", "green"], "at": "Friendly becomes cheerful"},
]
S["s16"][2]["w"] = 700

changed = set(F["tree_changed"])
def trow(name, path, depth, cue_same="git skips it", cue_diff="only three differ"):
    ch = path in changed or path == ""
    return {"name": name, "depth": depth, "kind": "tree", "note": "differs → open" if ch else "same hash → skip", "tone": "commit" if ch else "muted",
            "at": "compares the two root trees", "hl": cue_diff if ch else None, "dim": None if ch else cue_diff}
rows = [trow("(root tree)", "", 0), trow("docs/", "docs", 1), trow("src/", "src", 1), trow("app/", "src/app", 2), trow("lib/", "src/lib", 2),
        {"name": "f2.txt", "depth": 3, "kind": "blob", "note": "changed", "tone": "blob", "at": "the one file that changed", "hl": "the one file that changed"},
        trow("tests/", "tests", 1)]
rows = [{k: v for k, v in r_.items() if v is not None} for r_ in rows]
S["s17"] = [
    {"type": "files", "x": 160, "y": 180, "w": 900, "size": 30, "rows": rows},
    {"type": "stat", "x": 1200, "y": 180, "w": 560, "value": int(F["tree_changed_count"]), "decimals": 0, "suffix": f" of {F['tree_count']}",
     "label": "TREES OPENED", "tone": "commit", "size": 96, "at": "only three differ"},
    {"type": "stat", "x": 1200, "y": 420, "w": 560, "value": 1, "decimals": 0, "suffix": f" of {F['file_count']}", "label": "FILES CHANGED",
     "tone": "blob", "size": 96, "at": "the one file that changed"},
    {"type": "term", "x": 160, "y": 650, "w": 1600, "size": 26, "title": "~/app", "at": "A diff of a huge project",
     "lines": [{"cmd": "git diff --raw HEAD~1 HEAD", "at": "A diff of a huge project"}, {"print": F["diff_raw"], "tone": "blob", "at": "A diff of a huge project", "delay": 0.5}]},
]

S["s18"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1040, "size": 26, "title": "~/app", "at": "Move greet dot py",
     "lines": [{"cmd": "git mv greet.py hello.py   # and edit one line", "at": "Move greet dot py"},
               {"cmd": "git diff --cached --no-renames --name-status", "at": "lose one path and gain"},
               {"print": F["rename_off"], "tone": "red", "at": "lose one path and gain", "delay": 0.4},
               {"cmd": "git diff --cached -M --name-status", "at": "pairs up deleted and added"},
               {"print": F["rename_status"], "tone": "green", "at": "git reports a rename"},
               {"cmd": "git diff --cached -M | head -4", "at": "git reports a rename"},
               {"print": "\n".join(F["rename_hdr"].splitlines()[1:]), "tone": "ref", "at": "git reports a rename", "delay": 0.6}]},
    {"type": "bars", "x": 1260, "y": 230, "w": 500, "max": 100, "label_w": 200, "rh": 64, "gap": 24, "size": 24, "rows": [
        {"label": "similarity", "value": int(F["rename_status"][1:4]), "text": f"{int(F['rename_status'][1:4])}%", "tone": "green", "at": "Sixty eight percent similar"},
        {"label": "threshold", "value": 50, "text": F["rename_threshold"], "tone": "muted", "at": "default threshold of fifty"}]},
    {"type": "term", "x": 160, "y": 690, "w": 1600, "size": 24, "title": "~/app · heavy rewrite", "at": "Rewrite the file heavily",
     "lines": [{"cmd": "git mv greet.py welcome.py && git diff --cached -M --name-status", "at": "Rewrite the file heavily"},
               {"print": F["rename_heavy"].replace("\n", "    "), "tone": "red", "at": "shown as a delete and"}]},
]

S["s19"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1600, "size": 30, "title": "~/app", "at": "Change an image",
     "lines": [{"cmd": "git diff logo.png", "at": "Change an image"}, {"print": F["bin_diff"], "tone": "blob", "at": "says binary files differ"},
               {"cmd": "git diff --stat logo.png", "at": "and stat gives the sizes"}, {"print": F["bin_stat"], "tone": "blob", "at": "and stat gives the sizes", "delay": 0.5}]},
    {"type": "split", "y": 480, "h": 260, "at": "Deltas for storage",
     "left": {"title": "deltas", "lines": ["for storage (episode 02)", "copy + insert, bytes"], "tone": "ref", "at": "Deltas for storage"},
     "right": {"title": "diffs", "lines": ["for people (this episode)", "keep · delete · insert, lines"], "tone": "green", "at": "diffs for people"}},
]

S["s20"] = [
    dict(BRANCH, mode="end", at=0.3, fill_at="So, git stores snapshots", fill_every=0.55, merge_at="Next time, episode six", next_at="where git has to combine"),
]

epkit.write(EP, S)
