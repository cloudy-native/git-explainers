#!/usr/bin/env python3
"""Episode 03 (the index): three versions of one file in HEAD, the index and the working tree; the binary index;
add -p; and reset --soft / --mixed / --hard.

  python3 -I demo/ep03.py   -> demo/build/ep03*/ and demo/out/ep03.json
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lib import ROOT, Repo, hexrow  # noqa: E402

F = {}
r = Repo("ep03")
F["git_version"] = r.git("--version")

GREET_V1 = "def greet(name):\n    return 'hello ' + name\n"
GREET_V2 = "def greet(name):\n    return 'Hello, ' + name\n"
GREET_V3 = "def greet(name):\n    return f'Hello, {name}!'\n"
r.write("README.md", "# greet\n")
r.write("greet.py", GREET_V1)
r.commit("Add greet")
F["c1_short"] = r.git("rev-parse", "--short", "HEAD")

# three trees: HEAD has v1, index gets v2, working tree has v3
r.write("greet.py", GREET_V2)
F["status_modified"] = r.git("status", "--short")
r.git("add", "greet.py")
F["status_staged"] = r.git("status", "--short")
r.write("greet.py", GREET_V3)
F["status_mm"] = r.git("status", "--short")
F["status_long"] = r.git("status")
F["head_blob"] = r.git("rev-parse", "--short", "HEAD:greet.py")
F["index_blob"] = r.git("rev-parse", "--short", ":greet.py")
F["wt_blob"] = r.git("hash-object", "greet.py")[:7]
F["v1_line"], F["v2_line"], F["v3_line"] = (v.splitlines()[1].strip() for v in (GREET_V1, GREET_V2, GREET_V3))
F["diff_cached"] = "\n".join(l for l in r.git("diff", "--cached", "--no-color").splitlines() if l.startswith(("+ ", "- ", "-    ", "+    ")))
F["diff_wt"] = "\n".join(l for l in r.git("diff", "--no-color").splitlines() if l.startswith(("-    ", "+    ")))
F["ls_stage"] = r.git("ls-files", "--stage")
F["ls_debug"] = "\n".join(r.git("ls-files", "--debug", "greet.py").splitlines()[:6])

# the index file itself
ib = (r.path / ".git" / "index").read_bytes()
F["index_bytes"] = str(len(ib))
F["index_head_hex"] = hexrow(ib, 12)
F["index_magic"] = ib[:4].decode()
F["index_version"] = str(int.from_bytes(ib[4:8], "big"))
F["index_entries"] = str(int.from_bytes(ib[8:12], "big"))
first = ib[12:12 + 62]
F["entry_ctime_hex"] = hexrow(first[0:8])
F["entry_mtime_hex"] = hexrow(first[8:16])
F["entry_size_hex"] = hexrow(first[36:40])
F["entry_size"] = str(int.from_bytes(first[36:40], "big"))
F["entry_sha_hex"] = hexrow(first[40:60])
F["entry_first_path"] = ib[12 + 62:12 + 62 + 9].split(b"\0")[0].decode()

# add -p on a file with two separate hunks: take the first, skip the second
p = Repo("ep03-patch")
body = "\n".join(f"line {i}" for i in range(1, 21)) + "\n"
p.write("notes.txt", body)
p.commit("Add notes")
lines = body.splitlines()
lines[1] = "line 2, fixed typo"
lines[17] = "line 18, half-finished idea"
p.write("notes.txt", "\n".join(lines) + "\n")
out = p.git("add", "-p", inp="y\nn\n", ok=True)
F["addp_out"] = "\n".join(l for l in out.splitlines() if l.strip())
F["addp_status"] = p.git("status", "--short")
F["addp_cached"] = "\n".join(l for l in p.git("diff", "--cached", "--no-color").splitlines() if l.startswith(("+line", "-line")))
F["addp_wt"] = "\n".join(l for l in p.git("diff", "--no-color").splitlines() if l.startswith(("+line", "-line")))

# reset modes, each from the same starting point: two commits, the second one undone three ways
for mode in ("soft", "mixed", "hard"):
    q = Repo(f"ep03-reset-{mode}")
    q.write("app.py", "print('v1')\n")
    q.commit("v1")
    q.write("app.py", "print('v2')\n")
    q.commit("v2")
    F[f"reset_{mode}_before"] = q.git("log", "--oneline")
    q.git("reset", f"--{mode}", "HEAD~1")
    F[f"reset_{mode}_log"] = q.git("log", "--oneline")
    F[f"reset_{mode}_status"] = q.git("status", "--short") or "(clean)"
    F[f"reset_{mode}_file"] = (q.path / "app.py").read_text().strip()
    F[f"reset_{mode}_index"] = q.git("show", ":app.py")
F["reset_v1"] = F["reset_soft_log"].split()[0]

# restore --staged: undo an add, keep the edit
s = Repo("ep03-restore")
s.write("app.py", "print('v1')\n")
s.commit("v1")
s.write("app.py", "print('v2')\n")
s.git("add", "app.py")
F["restore_before"] = s.git("status", "--short")
s.git("restore", "--staged", "app.py")
F["restore_after"] = s.git("status", "--short")

# a merge conflict: the index holds three versions of one path (stages 1, 2, 3)
m = Repo("ep03-conflict")
m.write("color.txt", "blue\n")
m.commit("Base")
m.tick()
m.git("switch", "-q", "-c", "theirs")
m.write("color.txt", "green\n")
m.commit("Make it green")
m.git("switch", "-q", "main")
m.write("color.txt", "red\n")
m.commit("Make it red")
F["merge_out"] = m.git("merge", "theirs", ok=True)
F["conflict_stage"] = m.git("ls-files", "--stage")
F["conflict_status"] = m.git("status", "--short")

out = ROOT / "out" / "ep03.json"
out.write_text(json.dumps(F, indent=1) + "\n")
print(f"{F['git_version']}: wrote {len(F)} facts")
