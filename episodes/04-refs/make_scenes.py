#!/usr/bin/env python3
"""Writes scenes/*.json for episode 04 from demo/out/ep04.json. Run after demo/ep04.py, then tools/build.py."""
import json
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import epkit  # noqa: E402

F = json.loads((EP / "../../demo/out/ep04.json").read_text())
SER = json.loads((EP / "../../design/branch-merge/facts.json").read_text())   # the series as a real git history
BRANCH = {"type": "branchline", "num": "04", "branch": "ep/04-refs", "commits": SER["c4"], "merge_hash": SER["main4"], "labels": [0, 3, 7, 11, 15, 18]}
S = {}
C1, C2, C3, C4 = F["c1"], F["c2"], F["c3"], F["c4"]


def chain(at, extra=(), refs=(), y=330, x0=360, dx=330, labels=("Start the app", "Add login", "Add logout"), ids=(C1, C2, C3), **kw):
    nodes = [{"id": f"c{k + 1}", "x": x0 + dx * k, "y": y, "label": h, "sub": s, "at": at, "delay": 0.15 * k, **({"parents": [f"c{k}"]} if k else {})}
             for k, (h, s) in enumerate(zip(ids, labels))]
    return {"type": "dag", "r": 28, "nodes": nodes + list(extra), "refs": list(refs), **kw}


S["s01"] = [
    {"type": "statement", "y": 230, "size": 130, "text": "How Git *Works*", "at": 0.2, "out": "We have seen how git"},
    {"type": "strip", "x": 400, "y": 300, "w": 260, "h": 90, "gap": 30, "size": 32, "tokens": ["objects", "packs", "index", "???"],
     "tones": ["blob", "ref", "tree", "commit"], "label": "EPISODES 01 – 03", "at": "We have seen how git", "out": "But a repository full"},
    {"type": "hash", "x": 160, "y": 270, "w": 1600, "align": "center", "size": 46, "text": F["c3_full"], "short": 0, "tone": "commit", "label": "QUICK: WHAT'S THIS?",
     "at": "Nobody remembers hashes", "out": "This is episode four"},
    dict(BRANCH, mode="start", at="This is episode four", branch_at="refs, the names git puts"),
]

S["s02"] = [
    chain("Here is a small repository", refs=[{"name": "main", "node": "c3", "at": "there is a file called main"}]),
    {"type": "files", "x": 160, "y": 520, "w": 760, "size": 30, "rows": [
        {"name": ".git/refs/heads/", "kind": "dir", "at": "Open dot git, refs"},
        {"name": "main", "depth": 1, "kind": "ref", "note": f"{F['ref_main_bytes']} bytes", "tone": "ref", "at": "there is a file called main", "hl": "forty one bytes"}]},
    {"type": "term", "x": 980, "y": 520, "w": 780, "size": 24, "title": "~/app", "at": "Inside is one line",
     "lines": [{"cmd": "cat .git/refs/heads/main", "at": "Inside is one line"}, {"print": F["ref_main"], "tone": "commit", "at": "the hash of the latest commit"}]},
    {"type": "statement", "y": 180, "size": 44, "text": "A branch: just a *name*, pointing at one commit.", "at": "That is the whole branch"},
]

S["s03"] = [
    chain(0.3, refs=[{"name": "main", "node": "c3", "at": 0.4}, {"name": "feature", "node": "c3", "side": "down", "at": "Git branch feature writes"}]),
    {"type": "files", "x": 160, "y": 560, "w": 760, "size": 30, "rows": [
        {"name": ".git/refs/heads/", "kind": "dir", "at": 0.3},
        {"name": "feature", "depth": 1, "kind": "ref", "note": F["ref_feature"][:7], "tone": "ref", "at": "Git branch feature writes", "hl": "Two names, one commit"},
        {"name": "main", "depth": 1, "kind": "ref", "note": F["ref_main"][:7], "tone": "ref", "at": 0.4, "hl": "Two names, one commit"}]},
    {"type": "strip", "x": 1000, "y": 580, "w": 360, "h": 80, "gap": 30, "size": 28, "tokens": ["0 files copied", "0 history copied"], "tones": ["tree", "tree"],
     "at": "No files are copied"},
    {"type": "chip", "x": 1000, "y": 700, "w": 760, "h": 80, "size": 28, "text": "branch for a five-minute experiment? sure", "tone": "blob", "at": "even a five minute experiment"},
]

S["s04"] = [
    chain(0.3, refs=[{"name": "main", "node": "c3", "at": 0.4}, {"name": "HEAD", "node": "c3", "tone": "commit", "lift": -70, "at": "That is the job of HEAD"}]),
    {"type": "term", "x": 160, "y": 520, "w": 900, "size": 28, "title": "~/app", "at": "a file directly inside",
     "lines": [{"cmd": "cat .git/HEAD", "at": "a file directly inside"}, {"print": F["head_file"], "tone": "ref", "at": "It says ref colon"},
               {"cmd": "git symbolic-ref HEAD", "at": "Git calls this a symbolic"}, {"print": F["symbolic_ref"], "tone": "ref", "at": "Git calls this a symbolic", "delay": 0.6}]},
    {"type": "flow", "x": 1120, "y": 540, "w": 640, "h": 110, "gap": 40, "title_size": 26, "sub_size": 20, "items": [
        {"title": "HEAD", "sub": "names a branch", "tone": "commit", "at": "HEAD names your current"},
        {"title": "main", "sub": "names a commit", "tone": "ref", "at": "and the branch names"}]},
    {"type": "text", "x": 1120, "y": 690, "w": 640, "size": 28, "color": "ink", "text": "a pointer to a *pointer*", "at": "a pointer to a pointer"},
]

S["s05"] = [
    chain(0.3, extra=[{"id": "c4", "x": 1350, "y": 470, "label": C4, "sub": "Add dark mode", "parents": ["c3"], "at": "Make a commit, add dark"}],
          refs=[{"name": "main", "node": "c3", "at": 0.4},
                {"name": "feature", "node": "c3", "side": "down", "at": 0.4, "moves": [{"node": "c4", "at": "The feature file now holds"}]},
                {"name": "HEAD", "node": "c3", "tone": "commit", "side": "down", "lift": 60, "at": "Switch to feature",
                 "moves": [{"node": "c4", "at": "The feature file now holds"}]}]),
    {"type": "swap", "x": 160, "y": 660, "w": 900, "h": 70, "size": 30, "align": "left", "boxed": True,
     "states": [{"text": f"HEAD: {F['head_file']}", "tone": "ref", "at": 0.4}, {"text": f"HEAD: {F['head_on_feature']}", "tone": "commit", "at": "it now says refs heads"}]},
    {"type": "swap", "x": 160, "y": 750, "w": 900, "h": 70, "size": 30, "align": "left", "boxed": True,
     "states": [{"text": f"feature: {F['ref_feature'][:7]}", "tone": "ref", "at": 0.4}, {"text": f"feature: {F['ref_feature_after_short']}", "tone": "tree", "at": "The feature file now holds"}]},
    {"type": "chip", "x": 1160, "y": 780, "w": 600, "h": 70, "size": 28, "text": "main doesn't move", "tone": "muted", "at": "Main does not move"},
]

S["s06"] = [
    chain(0.3, refs=[{"name": "main", "node": "c3", "at": 0.4},
                     {"name": "HEAD", "node": "c3", "tone": "commit", "lift": -70, "at": 0.4, "moves": [{"node": "c2", "at": "Switch directly to an older"}]}]),
    {"type": "term", "x": 160, "y": 520, "w": 1000, "size": 28, "title": "~/app", "at": "Switch directly to an older",
     "lines": [{"cmd": f"git switch --detach {C2}", "at": "Switch directly to an older"}, {"cmd": "cat .git/HEAD", "at": "It holds a raw commit"},
               {"print": F["head_detached"], "tone": "commit", "at": "It holds a raw commit", "delay": 0.5},
               {"cmd": "git status", "at": "Git status says HEAD"}, {"print": F["status_detached"], "tone": "commit", "at": "Git status says HEAD", "delay": 0.5}]},
    {"type": "cards", "x": 1220, "w": 540, "y": 520, "h": 130, "cols": 1, "gap": 20, "title_size": 28, "sub_size": 22, "items": [
        {"title": "nothing is broken", "lines": ["look around, build, even commit"], "tone": "tree", "at": "Nothing is broken"},
        {"title": "but…", "lines": ["new commits belong to no branch"], "tone": "commit", "at": "But new commits made here"}]},
]

S["s07"] = [
    chain(0.3, refs=[{"name": "v0.1", "node": "c1", "tone": "tag", "at": "A lightweight tag is"}]),
    {"type": "chip", "x": 820, "y": 178, "w": 360, "h": 56, "size": 24, "text": "refs/tags/v1.0 →", "tone": "tag", "at": "Its ref points at a tag"},
    {"type": "object", "x": 1220, "y": 150, "w": 540, "kind": "tag", "title": "tag object", "hash": F["tag_annot_file"], "hash_size": 18,
     "lines": [f"object {F['c3']}…", "type commit", "tag v1.0 · tagger Ada"], "size": 24, "at": "Its ref points at a tag"},
    {"type": "arrow", "x1": 1230, "y1": 380, "x2": 1060, "y2": 345, "tone": "tag", "at": "That object then points"},
    {"type": "split", "y": 560, "h": 200, "at": "Tags are refs too",
     "left": {"title": "lightweight", "lines": ["a ref → a commit", f"cat-file -t v0.1 → {F['tag_light_type']}"], "tone": "tag", "at": "Ask git the type"},
     "right": {"title": "annotated", "lines": ["a ref → a tag object → a commit", f"cat-file -t v1.0 → {F['tag_annot_type']}"], "tone": "tag", "at": "An annotated tag is different"}},
]
S["s08"] = [
    chain(0.3, refs=[{"name": "main", "node": "c3", "at": 0.4},
                     {"name": "origin/main", "node": "c3", "tone": "muted", "side": "down", "at": "a new family of refs"}]),
    {"type": "term", "x": 160, "y": 560, "w": 900, "size": 28, "title": "~/app", "at": "Push to a remote called",
     "lines": [{"cmd": "git push origin main feature && git fetch", "at": "Push to a remote called"},
               {"cmd": "git branch -r", "at": "a new family of refs"}, {"print": F["remote_branches"], "tone": "ref", "at": "a new family of refs", "delay": 0.6}]},
    {"type": "cards", "x": 1120, "w": 640, "y": 560, "h": 110, "cols": 1, "gap": 18, "title_size": 26, "sub_size": 22, "items": [
        {"title": "where origin was", "lines": ["the last time you talked to it"], "tone": "ref", "at": "git's memory of where"},
        {"title": "you never commit to it", "lines": ["fetch moves it"], "tone": "muted", "at": "You never commit to them"}]},
]

rs = F["refspec"]
S["s09"] = [
    {"type": "statement", "y": 150, "size": 44, "text": "The rule lives in your config: a *refspec*.", "at": "The rule that maps"},
    {"type": "hexdump", "x": 160, "y": 300, "bytes": "+ refs/heads/* : refs/remotes/origin/*", "cell": 380, "cell_h": 90, "gap": 20, "size": 30, "at": "Plus refs heads star",
     "groups": [{"from": 0, "to": 0, "label": "force", "tone": "commit", "at": "The plus means"},
                {"from": 1, "to": 1, "label": "every branch on the remote", "tone": "ref", "at": "take every branch on"},
                {"from": 3, "to": 3, "label": "stored here, same name", "tone": "tree", "at": "and store it locally"}]},
    {"type": "term", "x": 200, "y": 620, "w": 1500, "size": 28, "title": "~/app", "at": "Plus refs heads star",
     "lines": [{"cmd": "git config --get remote.origin.fetch", "at": "Plus refs heads star"}, {"print": rs, "tone": "ref", "at": "Read it as"}]},
]
# hexdump tokens are whitespace-split; make the refspec pieces wide cells
S["s09"][1]["bytes"] = "+ refs/heads/* : refs/remotes/origin/*"

S["s10"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1100, "size": 22, "title": "~/app", "at": "Git for each ref lists",
     "lines": [{"cmd": "git for-each-ref --format='%(objectname:short) %(objecttype) %(refname)'", "at": "Git for each ref lists"}]
              + [{"print": l, "tone": ("tag" if " tag " in l else "ref" if "remotes" in l else "commit" if "tags" in l else "tree"),
                  "at": ("two local branches" if "heads" in l else "three remote-tracking refs" if "remotes" in l else "and two tags")}
                 for l in F["for_each_ref"].splitlines()]},
    {"type": "list", "x": 1300, "y": 220, "w": 460, "size": 28, "items": [
        {"text": "refs/heads/", "tone": "tree", "at": "two local branches"},
        {"text": "refs/remotes/", "tone": "ref", "at": "three remote-tracking refs"},
        {"text": "refs/tags/", "tone": "tag", "at": "and two tags"}]},
    {"type": "marker", "x": 164, "y": 466, "w": 375, "h": 40, "style": "box", "tone": "tag", "at": "except the annotated tag"},
    {"type": "statement", "y": 650, "size": 44, "text": "All just *refs*, in different folders.", "at": "They are all refs"},
]

S["s11"] = [
    {"type": "assemble", "n": 7, "x": 1000, "y": 180, "w": 760, "h": 240, "cw": 120, "ch": 50, "tones": ["ref", "tag"], "pack": "moves them into a single",
     "pack_x": 1060, "pack_y": 300, "pack_w": 640, "at": "thousands of tiny files"},
    {"type": "term", "x": 160, "y": 170, "w": 800, "size": 20, "title": ".git/packed-refs", "at": "called packed refs",
     "lines": [{"cmd": "git pack-refs --all && cat .git/packed-refs", "at": "Git pack refs, which"}, {"print": F["packed_refs"], "at": "called packed refs"}]},
    {"type": "files", "x": 1000, "y": 520, "w": 760, "size": 28, "rows": [
        {"name": ".git/refs/heads/", "kind": "dir", "note": "(empty)", "tone": "muted", "at": "The refs heads folder is now"}]},
    {"type": "flow", "x": 1000, "y": 640, "w": 760, "h": 110, "gap": 40, "title_size": 24, "sub_size": 20, "items": [
        {"title": "loose file?", "sub": "refs/heads/main", "tone": "ref", "at": "Git checks for a loose"},
        {"title": "then packed-refs", "sub": "one line per ref", "tone": "tree", "at": "then the packed file"}]},
]

S["s12"] = [
    {"type": "split", "y": 200, "h": 300, "at": "Files and one big text",
     "left": {"title": "files (classic)", "lines": ["refs/heads/main", "refs/tags/v1.0", "packed-refs"], "tone": "ref", "at": "Files and one big text"},
     "right": {"title": "reftable", "lines": ["reftable/tables.list", "reftable/0x…01-0x…02-….ref", "sorted · binary · atomic"], "tone": "tree", "at": "called reftable"}},
    {"type": "term", "x": 160, "y": 560, "w": 1600, "size": 25, "title": "~/new", "at": "Create a repository with ref",
     "lines": [{"cmd": "git init --ref-format=reftable && ls .git/reftable", "at": "Create a repository with ref"},
               {"print": F["reftable_files"], "tone": "tree", "at": "a reftable folder"},
               {"cmd": "git rev-parse --show-ref-format", "at": "The commands you type"}, {"print": F["reftable_format"], "tone": "tree", "at": "The commands you type", "delay": 0.5}]},
    {"type": "chip", "x": 1500, "y": 130, "w": 260, "h": 54, "size": 22, "text": "git 2.45+", "tone": "ref", "at": "Since version two point"},
]

S["s13"] = [
    {"type": "statement", "y": 150, "size": 52, "text": "The part that *saves careers*.", "at": "Now the part that saves", "out": "Someone runs reset"},
    chain("Here is a fresh repository", ids=(F["o1"], F["o2"], F["o3"]), refs=[{"name": "main", "node": "c3", "at": "Here is a fresh repository",
                                                                             "moves": [{"node": "c1", "at": "Someone runs reset"}]}]),
    {"type": "term", "x": 160, "y": 520, "w": 1600, "size": 28, "title": "~/oops", "at": "Someone runs reset",
     "lines": [{"cmd": "git reset --hard HEAD~2", "at": "Someone runs reset"}, {"cmd": "git log --oneline", "at": "Git log now shows"},
               {"print": F["after_reset"], "tone": "commit", "at": "Git log now shows", "delay": 0.5}]},
    {"type": "marker", "x": 640, "y": 280, "w": 440, "h": 140, "style": "circle", "tone": "red", "at": "seem to be gone"},
]

S["s14"] = [
    chain(0.3, ids=(F["o1"], F["o2"], F["o3"]), refs=[{"name": "main", "node": "c1", "at": 0.4}]),
    {"type": "term", "x": 160, "y": 450, "w": 1600, "size": 22, "title": "~/oops", "at": "Ask git fsck",
     "lines": [{"cmd": "git fsck --unreachable --no-reflogs", "at": "Ask git fsck"}, {"print": F["fsck_unreach"], "tone": "commit", "at": "and there they are"}]},
    {"type": "strip", "x": 160, "y": 800, "w": 300, "h": 64, "gap": 20, "size": 24, "tokens": ["2 commits", "2 trees", "2 blobs"], "tones": ["commit", "tree", "blob"],
     "at": "Two commits, two trees"},
    {"type": "chip", "x": 1160, "y": 800, "w": 600, "h": 64, "size": 24, "text": "unreferenced ≠ deleted", "tone": "tree", "at": "But they are not deleted"},
]

S["s15"] = [
    {"type": "files", "x": 160, "y": 170, "w": 700, "size": 28, "rows": [
        {"name": ".git/logs/", "kind": "dir", "at": "git appends a line"}, {"name": "HEAD", "depth": 1, "kind": "file", "at": "git appends a line"},
        {"name": "refs/heads/main", "depth": 1, "kind": "file", "at": "git appends a line"}]},
    {"type": "hexdump", "x": 900, "y": 180, "bytes": "old new who when why", "cell": 150, "gap": 14, "size": 26, "at": "the old hash, the new",
     "groups": [{"from": 0, "to": 1, "label": "hash → hash", "tone": "commit", "at": "the old hash, the new"},
                {"from": 2, "to": 3, "label": "Ada · time", "tone": "ref", "at": "who, when"},
                {"from": 4, "to": 4, "label": "reset: …", "tone": "tree", "at": "and why"}]},
    {"type": "term", "x": 160, "y": 430, "w": 1600, "size": 28, "title": "~/oops", "at": "Git reflog shows it",
     "lines": [{"cmd": "git reflog", "at": "Git reflog shows it"}] + [
         {"print": l, "tone": ("commit" if "HEAD@{1}" in l else "ink"), "at": "Git reflog shows it", "delay": 0.2 * k,
          **({"hl": [{"at": "is the commit we just lost", "tone": "commit"}]} if "HEAD@{1}" in l else {})}
         for k, l in enumerate(F["reflog"].splitlines())]},
]

S["s16"] = [
    chain(0.3, ids=(F["o1"], F["o2"], F["o3"]), refs=[{"name": "main", "node": "c1", "at": 0.4, "moves": [{"node": "c3", "at": "The branch jumps back"}]}]),
    {"type": "term", "x": 160, "y": 480, "w": 1600, "size": 27, "title": "~/oops", "at": "So the fix is one command",
     "lines": [{"cmd": "git reset --hard HEAD@{1}", "at": "Reset dash dash hard to HEAD"},
               {"cmd": "git log --oneline", "at": "git log shows all three"}, {"print": F["after_rescue"], "tone": "tree", "at": "git log shows all three", "delay": 0.5},
               {"cmd": "git reflog -2", "at": "Even the rescue is recorded"}, {"print": F["reflog_after"], "tone": "ref", "at": "the reflog now has a new"}]},
    {"type": "chip", "x": 1260, "y": 160, "w": 500, "h": 70, "size": 28, "text": "undo the undo", "tone": "tree", "at": "You can undo the undo"},
]

S["s17"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1600, "size": 27, "title": "~/app", "at": "delete feature with a capital",
     "lines": [{"cmd": "git branch -D feature", "at": "delete feature with a capital"}, {"cmd": "git branch", "at": "The branch is gone"},
               {"print": F["branch_deleted"], "at": "The branch is gone", "delay": 0.5},
               {"cmd": "git reflog | grep -i 'dark\\|feature'", "at": "But the reflog for HEAD"}]
              + [{"print": l, "tone": "tree" if "dark mode" in l else "ink", "at": "still remembers committing", "delay": 0.2 * k}
                 for k, l in enumerate(F["reflog_feature"].splitlines())]},
    {"type": "term", "x": 160, "y": 640, "w": 1600, "size": 27, "title": "~/app", "at": "Create a new branch at",
     "lines": [{"cmd": f"git branch feature {C4}", "at": "Create a new branch at"}, {"print": "(the work is back)", "tone": "tree", "at": "and the work is back"}]},
]

S["s18"] = [
    {"type": "bars", "x": 160, "y": 220, "w": 1600, "max": 90, "label_w": 560, "rh": 80, "gap": 40, "rows": [
        {"label": "reflog entries", "value": 90, "text": "90 days", "tone": "ref", "at": "reflog entries expire after"},
        {"label": "…for commits on no branch", "value": 30, "text": "30 days", "tone": "commit", "at": "expire after thirty"},
        {"label": "gc prune grace period", "value": 14, "text": "2 weeks", "tone": "blob", "at": "older than two weeks"}]},
    {"type": "text", "x": 160, "y": 560, "w": 1600, "size": 24, "font": "mono", "color": "muted",
     "text": "gc.reflogExpire · gc.reflogExpireUnreachable · gc.pruneExpire (defaults)", "at": "By default, reflog entries"},
    {"type": "statement", "y": 650, "size": 52, "text": "Weeks, not *seconds*.", "at": "So you have weeks"},
]

S["s19"] = [
    {"type": "split", "y": 220, "h": 300, "at": "Two limits are worth",
     "left": {"title": "local only", "lines": ["never pushed", "a fresh clone starts empty"], "tone": "ref", "at": "The reflog is local"},
     "right": {"title": "commits only", "lines": ["uncommitted work was", "never an object"], "tone": "commit", "at": "And it only records commits"}},
    {"type": "statement", "y": 640, "size": 56, "text": "Commit early. Git will *protect you*.", "at": "Commit early"},
]

S["s20"] = [
    dict(BRANCH, mode="end", at=0.3, fill_at="So, refs are just names", fill_every=0.55, merge_at="Next time, episode five", next_at="how git actually calculates"),
]

epkit.write(EP, S)
