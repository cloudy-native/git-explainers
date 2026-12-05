#!/usr/bin/env python3
"""Episode 02 (packfiles): a repository with 40 versions of one big file, before and after git gc.

  python3 -I demo/ep02.py   -> demo/build/ep02/ and demo/out/ep02.json
"""
import hashlib
import json
import re
import zlib
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lib import ROOT, Repo, hexrow  # noqa: E402

F = {}
r = Repo("ep02")
F["git_version"] = r.git("--version")


def table(version):
    """A 3,000-line inventory; each version edits a handful of rows (deterministic)."""
    rows = ["id,item,count,price"]
    for i in range(1, 3001):
        h = hashlib.sha1(f"{i}".encode()).hexdigest()
        count = (i * 7 + 3 * sum(1 for v in range(1, version + 1) if (i * 13 + v * 31) % 997 == 0)) % 500
        rows.append(f"{i:04d},item-{h[:6]},{count},{(i * 37) % 1000 / 10:.2f}")
    return "\n".join(rows) + "\n"


r.write("README.md", "# inventory\nA demo for packfiles.\n")
for v in range(1, 41):
    r.write("inventory.csv", table(v))
    r.commit(f"Update inventory ({v})")
F["commits"] = r.git("rev-list", "--count", "HEAD")
F["csv_lines"] = str(len(table(1).splitlines()))
F["csv_bytes"] = str(len(table(40).encode()))
F["csv_kib"] = f"{len(table(40).encode()) / 1024:.0f}"
F["csv_versions"] = "40"

# what changed between two versions (it is tiny)
F["diff_stat_last"] = r.git("diff", "--shortstat", "HEAD~1", "HEAD")

# before gc: loose objects
cv = dict(l.split(": ") for l in r.git("count-objects", "-v").splitlines())
F["loose_count"] = cv["count"]
F["loose_kib"] = cv["size"]
F["count_before"] = r.git("count-objects", "-vH")
raw_total = sum(len(table(v).encode()) for v in range(1, 41))
F["raw_total_kib"] = f"{raw_total / 1024:.0f}"
F["raw_total_mib"] = f"{raw_total / 1024 / 1024:.1f}"
# one loose blob on disk vs its raw size
blob = r.git("rev-parse", "HEAD:inventory.csv")
F["blob_last"] = blob
F["blob_last_short"] = blob[:7]
loose = (r.path / ".git" / "objects" / blob[:2] / blob[2:]).read_bytes()
F["blob_loose_kib"] = f"{len(loose) / 1024:.0f}"
F["blob_raw_kib"] = f"{len(table(40).encode()) / 1024:.0f}"
F["zlib_ratio"] = f"{len(table(40).encode()) / len(loose):.1f}"

# gc packs everything
r.git("gc", "-q")
cv2 = dict(l.split(": ") for l in r.git("count-objects", "-v").splitlines())
F["after_loose"] = cv2["count"]
F["in_pack"] = cv2["in-pack"]
F["packs"] = cv2["packs"]
F["size_pack_kib"] = cv2["size-pack"]
F["count_after"] = r.git("count-objects", "-vH")
packdir = r.path / ".git" / "objects" / "pack"
files = sorted(p.name for p in packdir.iterdir())
F["pack_files"] = "\n".join(files)
pack = next(p for p in packdir.iterdir() if p.suffix == ".pack")
idx = pack.with_suffix(".idx")
F["pack_name"] = pack.name
F["pack_short"] = pack.stem[5:12]
pb = pack.read_bytes()
F["pack_head_hex"] = hexrow(pb, 12)
F["pack_magic"] = pb[:4].decode()
F["pack_version"] = str(int.from_bytes(pb[4:8], "big"))
F["pack_count"] = str(int.from_bytes(pb[8:12], "big"))
F["pack_kib"] = f"{len(pb) / 1024:.0f}"
F["pack_trailer_hex"] = hexrow(pb[-20:], 8) + " …"
ib = idx.read_bytes()
F["idx_head_hex"] = hexrow(ib, 8)
F["idx_kib"] = f"{len(ib) / 1024:.1f}"
fan = [int.from_bytes(ib[8 + 4 * k: 12 + 4 * k], "big") for k in range(256)]
F["idx_fan"] = json.dumps(fan)
F["idx_fan_00"], F["idx_fan_7f"], F["idx_fan_ff"] = str(fan[0]), str(fan[0x7f]), str(fan[0xff])
F["savings_x"] = f"{raw_total / len(pb):.0f}"

# verify-pack: which objects are deltas, of what, how deep
vp = r.git("verify-pack", "-v", str(idx))
lines = vp.splitlines()
objs = [l for l in lines if re.match(r"^[0-9a-f]{40} ", l)]
deltas = [l for l in objs if len(l.split()) >= 7]
F["vp_objects"] = str(len(objs))
F["pack_ids_sorted"] = json.dumps(sorted(l.split()[0][:7] for l in objs))
F["vp_deltas"] = str(len(deltas))
F["vp_nondelta"] = re.search(r"non delta: (\d+)", vp).group(1)
F["vp_chains"] = "\n".join(l for l in lines if l.startswith("chain length"))
F["vp_sample"] = "\n".join([next(l for l in objs if " blob " in l and len(l.split()) < 7)] +
                           [l for l in deltas if " blob " in l][:3])
# a delta blob of inventory.csv: its sizes and base
info = r.git("cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize) %(objectsize:disk) %(deltabase)",
             inp="\n".join(r.git("rev-parse", f"HEAD~{k}:inventory.csv") for k in range(0, 5)) + "\n")
F["batch_check"] = info
rows = [l.split() for l in info.splitlines()]
full = [x for x in rows if set(x[4]) == {"0"}]
dl = [x for x in rows if set(x[4]) != {"0"}]
F["full_name"] = full[0][0][:7] if full else ""
F["full_size"], F["full_disk"] = (full[0][2], full[0][3]) if full else ("", "")
F["delta_name"], F["delta_size"], F["delta_disk"], F["delta_base"] = (dl[0][0][:7], dl[0][2], dl[0][3], dl[0][4][:7]) if dl else ("", "", "", "")
F["pack_window"] = r.git("config", "--get", "pack.window", ok=True) or "10 (default)"
F["pack_depth"] = r.git("config", "--get", "pack.depth", ok=True) or "50 (default)"

# commit-graph written by gc
cg = r.path / ".git" / "objects" / "info" / "commit-graph"
F["commit_graph"] = "yes" if cg.exists() else "no"
F["commit_graph_kib"] = f"{cg.stat().st_size / 1024:.1f}" if cg.exists() else "0"
F["commit_graph_head"] = hexrow(cg.read_bytes(), 8) if cg.exists() else ""

# a partial clone: commits and trees now, blobs on demand
r.git("config", "uploadpack.allowFilter", "true")
pc = Repo("ep02-partial", init=False)
pc.git("clone", "-q", "--filter=blob:none", "--no-checkout", f"file://{r.path}", str(pc.path), cwd=pc.path.parent)
F["partial_cmd"] = "git clone --filter=blob:none file://…/ep02"
pcv = dict(l.split(": ") for l in pc.git("count-objects", "-v").splitlines())
F["partial_in_pack"] = pcv["in-pack"]
F["partial_kib"] = pcv["size-pack"]
F["partial_promisor"] = "yes" if any(p.suffix == ".promisor" for p in (pc.path / ".git" / "objects" / "pack").iterdir()) else "no"
F["full_in_pack"] = F["in_pack"]

out = ROOT / "out" / "ep02.json"
out.write_text(json.dumps(F, indent=1) + "\n")
print(f"{F['git_version']}: wrote {len(F)} facts")
for k in ("loose_count", "loose_kib", "raw_total_kib", "in_pack", "size_pack_kib", "pack_kib", "savings_x", "vp_deltas", "partial_in_pack", "partial_kib"):
    print(f"  {k:<16} {F[k]}")
