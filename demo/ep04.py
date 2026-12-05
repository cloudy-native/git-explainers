#!/usr/bin/env python3
"""Episode 04 (refs, HEAD and the reflog): branch files, symbolic and detached HEAD, packed-refs, tags, remote-tracking
refs and refspecs, the reflog as a safety net, unreachable objects, and the reftable format.

  python3 -I demo/ep04.py   -> demo/build/ep04*/ and demo/out/ep04.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lib import ROOT, Repo  # noqa: E402

F = {}
r = Repo("ep04")
F["git_version"] = r.git("--version")
for k, msg in enumerate(["Start the app", "Add login", "Add logout"], 1):
    r.write("app.py", "".join(f"step {i}\n" for i in range(1, k + 1)))
    r.commit(msg)
F["main_log"] = r.git("log", "--oneline")
c = r.git("rev-list", "--reverse", "HEAD").split()
F["c1"], F["c2"], F["c3"] = (x[:7] for x in c)
F["c3_full"] = c[2]
F["ref_main"] = (r.path / ".git/refs/heads/main").read_text().rstrip("\n")
F["ref_main_bytes"] = str(len((r.path / ".git/refs/heads/main").read_bytes()))
F["head_file"] = (r.path / ".git/HEAD").read_text().rstrip("\n")
F["symbolic_ref"] = r.git("symbolic-ref", "HEAD")

# a branch is created by writing one file
r.tick()
r.git("branch", "feature")
F["ref_feature"] = (r.path / ".git/refs/heads/feature").read_text().rstrip("\n")
F["heads_ls"] = "  ".join(sorted(p.name for p in (r.path / ".git/refs/heads").iterdir()))
r.tick()
r.git("switch", "-q", "feature")
F["head_on_feature"] = (r.path / ".git/HEAD").read_text().rstrip("\n")
r.write("app.py", "step 1\nstep 2\nstep 3\nstep 4: dark mode\n")
r.commit("Add dark mode")
F["c4"] = r.git("rev-parse", "--short", "HEAD")
F["ref_feature_after"] = (r.path / ".git/refs/heads/feature").read_text().rstrip("\n")
F["ref_feature_after_short"] = F["ref_feature_after"][:7]

# detached HEAD
r.tick()
r.git("switch", "-q", "--detach", F["c2"])
F["head_detached"] = (r.path / ".git/HEAD").read_text().rstrip("\n")
F["status_detached"] = r.git("status").splitlines()[0]
r.tick()
r.git("switch", "-q", "main")

# tags: lightweight vs annotated
r.tick()
r.git("tag", "v0.1", F["c1"])
r.git("tag", "-a", "v1.0", "-m", "First release", F["c3"])
F["tag_light_type"] = r.git("cat-file", "-t", "v0.1")
F["tag_annot_type"] = r.git("cat-file", "-t", "v1.0")
F["tag_light_file"] = (r.path / ".git/refs/tags/v0.1").read_text().rstrip("\n")
F["tag_annot_file"] = (r.path / ".git/refs/tags/v1.0").read_text().rstrip("\n")
F["tag_annot_peeled"] = r.git("rev-parse", "v1.0^{commit}")

# a remote and remote-tracking refs
origin = Repo("ep04-origin.git", init=False)
origin.git("init", "-q", "--bare", "-b", "main")
r.git("remote", "add", "origin", str(origin.path))
r.tick()
r.git("push", "-q", "origin", "main", "feature")
r.git("fetch", "-q", "origin")
F["remote_branches"] = r.git("branch", "-r")
F["refspec"] = r.git("config", "--get", "remote.origin.fetch")
F["remote_ref_file"] = (r.path / ".git/refs/remotes/origin/main").read_text().rstrip("\n")[:7]
F["for_each_ref"] = r.git("for-each-ref", "--format=%(objectname:short) %(objecttype) %(refname)")

# packed-refs
r.git("pack-refs", "--all")
F["packed_refs"] = (r.path / ".git/packed-refs").read_text().rstrip("\n")
F["heads_ls_after_pack"] = "  ".join(sorted(p.name for p in (r.path / ".git/refs/heads").iterdir())) or "(empty)"

# the reflog: a hard reset, then the rescue (a fresh repository with no remote or tags, so nothing else holds the commits)
o = Repo("ep04-oops")
for k, msg in enumerate(["Start the app", "Add login", "Add logout"], 1):
    o.write("app.py", "".join(f"step {i}\n" for i in range(1, k + 1)))
    o.commit(msg)
F["before_reset"] = o.git("log", "--oneline")
o.tick()
o.git("reset", "-q", "--hard", "HEAD~2")
F["after_reset"] = o.git("log", "--oneline")
F["reflog"] = o.git("reflog")
F["fsck_unreach"] = o.git("fsck", "--unreachable", "--no-reflogs", ok=True)
F["fsck_unreach_count"] = str(len([l for l in F["fsck_unreach"].splitlines() if l.startswith("unreachable")]))
F["fsck_unreach_commits"] = "\n".join(l for l in F["fsck_unreach"].splitlines() if "commit" in l)
o.tick()
o.git("reset", "-q", "--hard", "HEAD@{1}")
F["after_rescue"] = o.git("log", "--oneline")
F["reflog_after"] = o.git("reflog", "-2")
F["reflog_file_line"] = (o.path / ".git/logs/HEAD").read_text().splitlines()[-1]
oc = o.git("rev-list", "--reverse", "HEAD").split()
F["o1"], F["o2"], F["o3"] = (x[:7] for x in oc)
F["gc_reflog_expire"] = "90 days"
F["gc_reflog_expire_unreachable"] = "30 days"
F["gc_prune_expire"] = "2 weeks"

# a deleted branch, found again in the reflog
r.git("branch", "-q", "-D", "feature")
F["branch_deleted"] = r.git("branch")
F["reflog_feature"] = "\n".join(l for l in r.git("reflog", "-12").splitlines() if "dark mode" in l or "feature" in l)[:400]

# reftable: the same refs in a different on-disk format
t = Repo("ep04-reftable", init=False)
t.git("init", "-q", "-b", "main", "--ref-format=reftable")
t.write("a.txt", "a\n")
t.commit("One")
F["reftable_ls"] = "  ".join(sorted(p.name + ("/" if p.is_dir() else "") for p in (t.path / ".git").iterdir()))
F["reftable_files"] = "  ".join(sorted(p.name for p in (t.path / ".git" / "reftable").iterdir()))
F["reftable_format"] = t.git("rev-parse", "--show-ref-format")
F["files_format"] = r.git("rev-parse", "--show-ref-format")

out = ROOT / "out" / "ep04.json"
out.write_text(json.dumps(F, indent=1) + "\n")
print(f"{F['git_version']}: wrote {len(F)} facts")
