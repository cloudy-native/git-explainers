#!/usr/bin/env python3
"""Episode 05 (diff algorithms): git stores snapshots and computes diffs on demand; the edit graph and Myers' greedy
search (run here in Python on Myers' own example, then checked against git); hunks; Myers vs patience vs histogram on
a real file; sliders and the indent heuristic; word diff; tree walks by hash; rename detection; binary files.

  python3 -I demo/ep05.py   -> demo/build/ep05*/ and demo/out/ep05.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _lib import ROOT, Repo  # noqa: E402

F = {}


def myers(a, b):
    """Myers 1986, greedy forward search. Returns (D, frontier per d as [(k, x, y)], path as [(x, y), ...] with snakes)."""
    n, m = len(a), len(b)
    v = {1: 0}
    trace, frontier = [], []
    for d in range(n + m + 1):
        trace.append(dict(v))
        row = []
        for k in range(-d, d + 1, 2):
            x = v[k + 1] if (k == -d or (k != d and v[k - 1] < v[k + 1])) else v[k - 1] + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x, y = x + 1, y + 1
            v[k] = x
            row.append([k, x, y])
            if x >= n and y >= m:
                frontier.append(row)
                # backtrack to the path
                pts = [(x, y)]
                for dd in range(d, 0, -1):
                    vv = trace[dd]
                    k = x - y
                    pk = k + 1 if (k == -dd or (k != dd and vv[k - 1] < vv[k + 1])) else k - 1
                    px = vv[pk]
                    py = px - pk
                    sx, sy = (px, py + 1) if pk == k + 1 else (px + 1, py)   # the edit step: down (insert) or right (delete)
                    while x > sx and y > sy:   # snake back
                        x, y = x - 1, y - 1
                        pts.append((x, y))
                    pts.append((px, py))
                    x, y = px, py
                while x > 0 and y > 0:
                    x, y = x - 1, y - 1
                    pts.append((x, y))
                return d, frontier, pts[::-1]
        frontier.append(row)


# ---- Myers' own example (Algorithmica 1:251, 1986): A = ABCABBA, B = CBABAC
A, B = "ABCABBA", "CBABAC"
D, front, path = myers(A, B)
F["my_a"], F["my_b"], F["my_d"] = A, B, str(D)
F["my_frontier"] = front
F["my_path"] = [list(p) for p in path]
F["my_lcs"] = "".join(A[x] for (x, y), (x2, y2) in zip(path, path[1:]) if x2 == x + 1 and y2 == y + 1)
F["my_lcs_len"] = str(len(F["my_lcs"]))

r = Repo("ep05")
F["git_version"] = r.git("--version")
r.write("a.txt", "".join(c + "\n" for c in A))
r.write("b.txt", "".join(c + "\n" for c in B))
dd = r.git("diff", "--no-index", "--diff-algorithm=myers", "a.txt", "b.txt", ok=True)
body = dd.split("\n", 4)[4]
F["my_git_hunk"] = body
F["my_git_changes"] = str(sum(1 for l in body.splitlines() if l[:1] in "+-" and not l.startswith(("+++", "---"))))

# ---- snapshots, not diffs: a small project, two commits
r.write("greet.py", 'def greet(name):\n    return "Hello, " + name\n\n\nprint(greet("world"))\n')
r.commit("Start greeting")
r.write("greet.py", 'def greet(name):\n    return f"Hello, {name}!"\n\n\nprint(greet("world"))\n')
r.commit("Use an f-string")
F["show_blob_old"] = r.git("cat-file", "-p", "HEAD~1:greet.py")
F["show_blob_new"] = r.git("cat-file", "-p", "HEAD:greet.py")
F["blob_old"] = r.git("rev-parse", "--short", "HEAD~1:greet.py")
F["blob_new"] = r.git("rev-parse", "--short", "HEAD:greet.py")
F["diff_greet"] = r.git("diff", "HEAD~1", "HEAD")
F["diff_greet_body"] = F["diff_greet"].split("\n", 4)[4]
F["diff_greet_hdr"] = "\n".join(F["diff_greet"].splitlines()[:4])

# ---- a hunk header with function context: a longer file, one line changed in the middle
lines = ["import sys", "", "", "def parse(argv):", "    opts = {}", "    for arg in argv:", "        if arg.startswith('--'):",
         "            key, _, val = arg[2:].partition('=')", "            opts[key] = val or True", "    return opts", "", "",
         "def main():", "    opts = parse(sys.argv[1:])", "    if opts.get('verbose'):", "        print('verbose on')",
         "    print('done')", "", "", "main()"]
r.write("cli.py", "\n".join(lines) + "\n")
r.commit("Add cli")
lines[15] = "        print('verbose mode', file=sys.stderr)"
r.write("cli.py", "\n".join(lines) + "\n")
F["hunk_cli"] = r.git("diff", "cli.py").split("\n", 4)[4]
F["hunk_cli_header"] = F["hunk_cli"].splitlines()[0]
r.git("checkout", "-q", "--", "cli.py")

# ---- Myers vs patience vs histogram on the same change (a C file: add fib, drop fact, trim a printf)
OLD_C = """#include <stdio.h>

// Frobs foo heartily
int frobnitz(int foo)
{
    int i;
    for(i = 0; i < 10; i++)
    {
        printf("Your answer is: ");
        printf("%d\\n", foo);
    }
}

int fact(int n)
{
    if(n > 1)
    {
        return fact(n-1) * n;
    }
    return 1;
}

int main(int argc, char **argv)
{
    frobnitz(fact(10));
}
"""
NEW_C = """#include <stdio.h>

int fib(int n)
{
    if(n > 2)
    {
        return fib(n-1) + fib(n-2);
    }
    return 1;
}

// Frobs foo heartily
int frobnitz(int foo)
{
    int i;
    for(i = 0; i < 10; i++)
    {
        printf("%d\\n", foo);
    }
}

int main(int argc, char **argv)
{
    frobnitz(fib(10));
}
"""
r.write("frob.c", OLD_C)
r.commit("Add frob.c")
r.write("frob.c", NEW_C)
for alg in ("myers", "minimal", "patience", "histogram"):
    out = r.git("diff", f"--diff-algorithm={alg}", "frob.c").split("\n", 4)[4]
    F[f"c_{alg}"] = out
    F[f"c_{alg}_changes"] = str(sum(1 for l in out.splitlines()[1:] if l[:1] in "+-"))
    F[f"c_{alg}_stat"] = r.git("diff", "--shortstat", f"--diff-algorithm={alg}", "frob.c").strip()
F["c_old_lines"] = str(OLD_C.count("\n"))
F["c_new_lines"] = str(NEW_C.count("\n"))
ol, nl = OLD_C.splitlines(), NEW_C.splitlines()
uniq = [l for l in ol if ol.count(l) == 1 and nl.count(l) == 1]
F["c_unique_common"] = uniq
F["c_unique_count"] = str(len(uniq))
F["c_line_counts"] = {l or "(blank line)": ol.count(l) + nl.count(l) for l in ["{", "}", "", "    {", "    }", "    return 1;", "#include <stdio.h>"]}
# patience: unique common lines, then the longest run that keeps their order on both sides
pos = [(ol.index(l), nl.index(l), l) for l in uniq]
best = []
for i in range(len(pos)):   # tiny O(n^2) LIS on new-file positions, in old-file order
    pos.sort()
for i, p in enumerate(pos):
    cand = [q for q in best if q[-1][1] < p[1]]
    best.append((max(cand, key=len) if cand else []) + [p])
lis = max(best, key=len)
F["c_anchors"] = [p[2] for p in lis]
F["c_anchor_pairs"] = [[p[0] + 1, p[1] + 1] for p in lis]
F["c_unique_pairs"] = [[p[0] + 1, p[1] + 1] for p in sorted(pos)]
F["c_old"] = OLD_C.rstrip("\n")
F["c_new"] = NEW_C.rstrip("\n")
r.git("checkout", "-q", "--", "frob.c")

# ---- sliders: one more entry in a list; without and with the indent heuristic (default since git 2.14)
def routes(names):
    out = ["ROUTES = ["]
    for n in names:
        out += ["    {", f'        "path": "/{n}",', f'        "view": {n},', "    },"]
    return "\n".join(out + ["]"]) + "\n"


r.write("routes.py", routes(["home", "about"]))
r.commit("Add routes")
r.write("routes.py", routes(["home", "blog", "about"]))
F["slider_raw"] = r.git("diff", "--no-indent-heuristic", "routes.py").split("\n", 4)[4]
F["slider_indent"] = r.git("diff", "routes.py").split("\n", 4)[4]
r.commit("Add blog route")

# ---- word diff
r.write("README.md", "Greet prints a friendly hello to the world.\nRun it with python.\n")
r.commit("Add README")
r.write("README.md", "Greet prints a cheerful hello to anyone you name.\nRun it with python.\n")
F["word_line"] = r.git("diff", "-U0", "README.md").split("\n", 4)[4]
F["word_diff"] = r.git("diff", "--word-diff", "-U0", "README.md").split("\n", 4)[4]
r.commit("Reword README")

# ---- which files changed: trees compared by hash
for d in ("src/app", "src/lib", "docs", "tests"):
    for k in range(1, 4):
        r.write(f"{d}/f{k}.txt", f"{d} file {k}\n")
r.commit("Add project files")
before_trees = r.git("ls-tree", "-r", "-t", "HEAD").splitlines()
r.write("src/lib/f2.txt", "src/lib file 2, edited\n")
r.commit("Edit one file")
after_trees = r.git("ls-tree", "-r", "-t", "HEAD").splitlines()
bt = {l.split("\t")[1]: l.split()[2] for l in before_trees if " tree " in l}
at = {l.split("\t")[1]: l.split()[2] for l in after_trees if " tree " in l}
F["tree_paths"] = sorted(at)
F["tree_changed"] = sorted(p for p in at if bt.get(p) != at[p])
F["tree_same"] = sorted(p for p in at if bt.get(p) == at[p])
F["tree_count"] = str(len(at) + 1)                       # + the root tree
F["tree_changed_count"] = str(len(F["tree_changed"]) + 1)
F["file_count"] = str(sum(1 for l in after_trees if " blob " in l))
F["diff_raw"] = r.git("diff", "--raw", "--abbrev=7", "HEAD~1", "HEAD")
F["diff_stat_one"] = r.git("diff", "--stat", "HEAD~1", "HEAD")
F["root_old"] = r.git("rev-parse", "--short", "HEAD~1^{tree}")
F["root_new"] = r.git("rev-parse", "--short", "HEAD^{tree}")
F["docs_tree"] = r.git("rev-parse", "--short", "HEAD:docs")
F["docs_tree_old"] = r.git("rev-parse", "--short", "HEAD~1:docs")

# ---- renames: git stores no rename; diff guesses one from similarity (default threshold 50%)
r.git("mv", "greet.py", "hello.py")
r.write("hello.py", 'def greet(name):\n    return f"Hello, {name}!"\n\n\nprint(greet("there"))\n')
r.git("add", "-A")
F["rename_status"] = r.git("diff", "--cached", "-M", "--name-status")
F["rename_stat"] = r.git("diff", "--cached", "-M", "--stat").splitlines()[0].strip()
F["rename_hdr"] = "\n".join(r.git("diff", "--cached", "-M", "--", "hello.py", "greet.py").splitlines()[:4])
F["rename_off"] = r.git("diff", "--cached", "--no-renames", "--name-status")
F["rename_tree_old"] = r.git("ls-tree", "HEAD", "greet.py")
F["rename_threshold"] = "50%"
r.git("reset", "-q", "--hard")
# a heavy rewrite under a new name: no longer similar enough
r.git("mv", "greet.py", "welcome.py")
r.write("welcome.py", 'import sys\n\n\ndef welcome(who):\n    print(f"Welcome aboard, {who}.")\n\n\nwelcome(sys.argv[1])\n')
r.git("add", "-A")
F["rename_heavy"] = r.git("diff", "--cached", "-M", "--name-status")
r.git("reset", "-q", "--hard")

# ---- binary files
png1 = bytes.fromhex("89504e470d0a1a0a") + bytes(range(0, 120))
png2 = bytes.fromhex("89504e470d0a1a0a") + bytes(range(5, 133))
(r.path / "logo.png").write_bytes(png1)
r.commit("Add logo")
(r.path / "logo.png").write_bytes(png2)
F["bin_diff"] = r.git("diff", "logo.png").splitlines()[-1]
F["bin_stat"] = r.git("diff", "--stat", "logo.png").splitlines()[0].strip()
F["png_old_bytes"], F["png_new_bytes"] = str(len(png1)), str(len(png2))
r.commit("New logo")

F["log_p"] = "\n".join(r.git("log", "-p", "-1", "--format=%h %s", "HEAD~1").splitlines()[:1])
F["log_oneline"] = r.git("log", "--oneline", "-5")
out = ROOT / "out" / "ep05.json"
out.write_text(json.dumps(F, indent=1) + "\n")
print(f"{F['git_version']}: wrote {len(F)} facts; Myers D={D}, LCS={F['my_lcs']}, git changes={F['my_git_changes']}")
