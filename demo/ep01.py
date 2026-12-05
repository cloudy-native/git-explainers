#!/usr/bin/env python3
"""Build the example repo for the trailer, episode 1 and its Shorts, and capture every hash and output they show.

  python3 -I demo/ep01.py        -> demo/build/ep01/ (the repo) and demo/out/ep01.json (facts the scenes use as {{key}})

Deterministic: fixed author, committer and dates, so the same git version gives the same hashes every run.
Nothing on screen is typed by hand: scenes reference these keys, and tools/build.py refuses an unknown key.
"""
import hashlib
import json
import os
import shutil
import subprocess
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "build" / "ep01"
OUT = ROOT / "out" / "ep01.json"

ENV = dict(os.environ, GIT_AUTHOR_NAME="Ada", GIT_AUTHOR_EMAIL="ada@example.com", GIT_COMMITTER_NAME="Ada",
           GIT_COMMITTER_EMAIL="ada@example.com", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
           GIT_CONFIG_NOSYSTEM="1", TZ="UTC", LC_ALL="C")
F = {}


def git(*a, inp=None, date="2026-01-05T09:00:00+0000"):
    env = dict(ENV, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    return subprocess.run(["git", *a], cwd=REPO, env=env, input=inp, capture_output=True, text=True, check=True).stdout.rstrip("\n")


def write(path, text):
    p = REPO / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


shutil.rmtree(REPO, ignore_errors=True)
REPO.mkdir(parents=True)
F["git_version"] = git("--version")
git("init", "-q", "-b", "main")

# 1. a blob is just "blob <size>\0" + the bytes
hello = "hello\n"
F["hello_hash"] = git("hash-object", "--stdin", inp=hello)
F["hello_header"] = f"blob {len(hello.encode())}\\0"
F["hello_size"] = str(len(hello.encode()))
F["hello_dir"], F["hello_file"] = F["hello_hash"][:2], F["hello_hash"][2:]
F["hello_short"] = F["hello_hash"][:7]
F["hello2_hash"] = git("hash-object", "--stdin", inp="hello!\n")
F["hello2_short"] = F["hello2_hash"][:7]
F["hello_plain_sha1"] = hashlib.sha1(hello.encode()).hexdigest()          # what sha1sum says about the bare bytes
F["hello_header_sha1"] = hashlib.sha1(b"blob 6\0" + hello.encode()).hexdigest()
assert F["hello_header_sha1"] == F["hello_hash"]
F["empty_blob"] = git("hash-object", "--stdin", inp="")
F["empty_blob_short"] = F["empty_blob"][:7]
F["empty_tree"] = git("hash-object", "-t", "tree", "--stdin", inp="")
F["empty_tree_short"] = F["empty_tree"][:7]

# 2. first commit: README.md + hello.py
write("README.md", "# hello\nA tiny project.\n")
write("hello.py", "print('hello')\n")
git("add", "README.md", "hello.py")
F["c1_commit_out"] = git("commit", "-m", "First commit", date="2026-01-05T09:00:00+0000")
F["c1"] = git("rev-parse", "HEAD")
F["c1_short"] = F["c1"][:7]
F["t1"] = git("rev-parse", "HEAD^{tree}")
F["t1_short"] = F["t1"][:7]
F["c1_cat"] = git("cat-file", "-p", "HEAD")
F["t1_cat"] = git("cat-file", "-p", "HEAD^{tree}")
F["readme_hash"] = git("rev-parse", "HEAD:README.md")
F["readme_short"] = F["readme_hash"][:7]
F["hellopy_hash"] = git("rev-parse", "HEAD:hello.py")
F["hellopy_short"] = F["hellopy_hash"][:7]
F["hellopy_type"] = git("cat-file", "-t", F["hellopy_hash"])
F["hellopy_cat"] = git("cat-file", "-p", F["hellopy_hash"])
F["c1_type"] = git("cat-file", "-t", "HEAD")
F["t1_type"] = git("cat-file", "-t", "HEAD^{tree}")

# the raw, compressed file on disk for hello.py
raw = (REPO / ".git" / "objects" / F["hellopy_hash"][:2] / F["hellopy_hash"][2:]).read_bytes()
F["hellopy_zlib_hex"] = " ".join(f"{b:02x}" for b in raw[:16])
F["hellopy_zlib_len"] = str(len(raw))
F["hellopy_inflated"] = zlib.decompress(raw).decode().replace("\0", "\\0").rstrip("\n")

# 3. second commit: rename hello.py -> greet.py (same blob), edit README
git("mv", "hello.py", "greet.py")
write("README.md", "# hello\nA tiny project. Now with greet.py.\n")
git("add", "README.md")
F["c2_commit_out"] = git("commit", "-m", "Rename hello.py to greet.py", date="2026-01-06T10:30:00+0000")
F["c2"] = git("rev-parse", "HEAD")
F["c2_short"] = F["c2"][:7]
F["t2"] = git("rev-parse", "HEAD^{tree}")
F["t2_short"] = F["t2"][:7]
F["c2_cat"] = git("cat-file", "-p", "HEAD")
F["t2_cat"] = git("cat-file", "-p", "HEAD^{tree}")
F["greet_hash"] = git("rev-parse", "HEAD:greet.py")
F["greet_short"] = F["greet_hash"][:7]
F["readme2_short"] = git("rev-parse", "HEAD:README.md")[:7]
assert F["greet_hash"] == F["hellopy_hash"], "a rename must keep the blob"
F["count_c2"] = git("count-objects", "-v")
F["count_c2_short"] = git("count-objects")
F["object_count"] = str(sum(1 for p in (REPO / ".git" / "objects").glob("??/*")))
F["log_oneline"] = git("log", "--oneline")

# 4. a commit by hand, with plumbing only (on a side branch, so main is untouched)
blob = git("hash-object", "-w", "--stdin", inp="hello, plumbing\n")
F["hand_blob"] = blob
F["hand_blob_short"] = blob[:7]
tree = git("mktree", inp=f"100644 blob {blob}\tnote.txt\n")
F["hand_tree"] = tree
F["hand_tree_short"] = tree[:7]
commit = git("commit-tree", tree, "-p", F["c2"], "-m", "Made by hand", date="2026-01-07T12:00:00+0000")
F["hand_commit"] = commit
F["hand_commit_short"] = commit[:7]
git("update-ref", "refs/heads/by-hand", commit)
F["hand_commit_cat"] = git("cat-file", "-p", commit)

# raw tree bytes: "<mode> <name>\0" + 20 binary bytes per entry
traw = zlib.decompress((REPO / ".git" / "objects" / F["t1"][:2] / F["t1"][2:]).read_bytes())
hdr, body = traw.split(b"\0", 1)
F["t1_header"] = hdr.decode() + "\\0"
first = body[: body.index(b"\0") + 21]
F["t1_entry_text"] = first[: first.index(b"\0")].decode() + "\\0"
F["t1_entry_hex"] = " ".join(f"{b:02x}" for b in first[first.index(b"\0") + 1:])
F["t1_size"] = str(len(body))

# annotated tag on the second commit
git("tag", "-a", "v1.0", "-m", "First release", F["c2"], date="2026-01-06T11:00:00+0000")
F["tag_hash"] = git("rev-parse", "v1.0")
F["tag_short"] = F["tag_hash"][:7]
F["tag_cat"] = git("cat-file", "-p", "v1.0")
F["tag_type"] = git("cat-file", "-t", "v1.0")
F["c1_time"] = git("log", "-1", "--format=%ad", "--date=iso-strict", F["c1"])
F["short_default"] = git("rev-parse", "--short", F["c1"])
F["main_ref"] = (REPO / ".git" / "refs" / "heads" / "main").read_text().rstrip("\n")
F["main_ref_bytes"] = str(len((REPO / ".git" / "refs" / "heads" / "main").read_bytes()))
F["head_file"] = (REPO / ".git" / "HEAD").read_text().rstrip("\n")
_ls = sorted(p.name + ("/" if p.is_dir() else "") for p in (REPO / ".git").iterdir())
F["ls_git"] = "  ".join(_ls[:5]) + "\n" + "  ".join(_ls[5:])

F["diff_empty_c1"] = git("diff", "--stat", F["empty_tree"], F["c1"])
F["log_by_hand"] = git("log", "--oneline", "by-hand")
F["hand_commit_cat_head"] = "\n".join(F["hand_commit_cat"].split("\n")[:2])

# the same word in a SHA-256 repository
sha = REPO.parent / "ep01-sha256"
shutil.rmtree(sha, ignore_errors=True)
sha.mkdir(parents=True)
subprocess.run(["git", "init", "-q", "--object-format=sha256"], cwd=sha, env=ENV, check=True)
F["hello_sha256"] = subprocess.run(["git", "hash-object", "--stdin"], cwd=sha, env=ENV, input=hello, capture_output=True, text=True, check=True).stdout.strip()
F["hello_sha256_short"] = F["hello_sha256"][:7]

# shortening a hash until it is ambiguous: two blobs whose ids share the first five hex digits (found by search,
# in a separate repository so the main demo's object count stays honest)
amb = REPO.parent / "ep01-ambiguous"
shutil.rmtree(amb, ignore_errors=True)
amb.mkdir(parents=True)
subprocess.run(["git", "init", "-q"], cwd=amb, env=ENV, check=True)
seen = {}
for n in range(1, 10_000_000):
    body = f"note {n}\n"
    h = hashlib.sha1(f"blob {len(body)}\0{body}".encode()).hexdigest()
    if h[:5] in seen:
        pair = (seen[h[:5]], body)
        break
    seen[h[:5]] = body
ids = [subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=amb, env=ENV, input=b, capture_output=True, text=True, check=True).stdout.strip()
       for b in pair]
F["amb_a"], F["amb_b"] = ids
F["amb_a_body"], F["amb_b_body"] = pair[0].rstrip("\n"), pair[1].rstrip("\n")
common = 0
while ids[0][common] == ids[1][common]:
    common += 1
F["amb_common"] = str(common)
for k in (7, 6, 5, 4, 3):
    pre = ids[0][:k]
    r = subprocess.run(["git", "cat-file", "-p", pre], cwd=amb, env=ENV, capture_output=True, text=True)
    F[f"amb_p{k}"] = pre
    F[f"amb_out{k}"] = (r.stdout + r.stderr).rstrip("\n")

# 5. objects directory listing (two-char fan-out)
dirs = sorted(p.name for p in (REPO / ".git" / "objects").iterdir() if len(p.name) == 2)
F["object_dirs"] = " ".join(dirs)
F["object_dir_count"] = str(len(dirs))

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(F, indent=1) + "\n")
print(f"{F['git_version']}: wrote {len(F)} facts to {OUT.relative_to(ROOT.parent)}")
for k in ("hello_hash", "c1", "t1", "hellopy_hash", "c2", "hand_commit"):
    print(f"  {k:<14} {F[k]}")
