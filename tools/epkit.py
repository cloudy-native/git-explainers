"""Shared scene pieces for episode make_scenes.py scripts (tools/dsl.py + tools/gitels.py specs)."""
import json
from pathlib import Path

EPISODES = [("01", "Objects", "blob"), ("02", "Packfiles", "blob"), ("03", "The index", "tree"), ("04", "Refs", "ref"),
            ("05", "Diffs", "tree"), ("06", "Merge", "commit"), ("07", "Rebase", "commit"), ("08", "Worktrees", "tag"),
            ("09", "The wire", "ref")]


def series_line(line_at, here, here_at, came_from=None, y=400):
    """The series as a metro line; a 'you are here' pill lands on episode `here` (1-based), gliding from `came_from`."""
    nodes = []
    for k, (num, name, tone) in enumerate(EPISODES):
        n = {"id": f"e{k + 1}", "x": 230 + 190 * k if k < 8 else 1690, "y": y if k < 8 else y + 220, "label": num, "sub": name,
             "tone": tone, "at": line_at, "delay": 0.12 * k}
        if k:
            n["parents"] = [f"e{k}"]
        nodes.append(n)
    start = f"e{came_from or here}"
    ref = {"name": "you are here", "node": start, "tone": "commit", "at": here_at if not came_from else line_at}
    if came_from:
        ref["delay"] = 1.2
        ref["moves"] = [{"node": f"e{here}", "at": here_at}]
    return {"type": "dag", "r": 24, "nodes": nodes, "refs": [ref]}


def write(ep_dir, scenes):
    d = Path(ep_dir) / "scenes"
    d.mkdir(exist_ok=True)
    for sid, els in scenes.items():
        (d / f"{sid}.json").write_text(json.dumps({"els": els}, indent=1, ensure_ascii=False))
    print(f"wrote {len(scenes)} scenes to {d}")


def flap(ep_dir, sid, text, cells=14):
    """A split-flap (Solari) board, copied from the installed registry block under its own composition id, for one scene.
    Returns the episode.json "blocks" entry: the board runs the whole scene, behind its graphics."""
    ep_dir = Path(ep_dir)
    src = (ep_dir / "compositions" / "split-flap-board.html").read_text()
    cid = f"flap-{sid}"
    out = src.replace('"split-flap-board"', f'"{cid}"').replace("'split-flap-board'", f"'{cid}'")
    out = out.replace('data-duration="3.5"', 'data-duration="60"')
    (ep_dir / "compositions" / "flaps").mkdir(parents=True, exist_ok=True)
    (ep_dir / "compositions" / "flaps" / f"{cid}.html").write_text(out)
    return {"id": cid, "src": f"compositions/flaps/{cid}.html", "at": 0, "dur": "scene",
            "vars": {"boardText": text, "cellCount": cells, "flipDuration": 0.05, "cellStagger": 0.04,
                     "flapAlphabet": " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,'-"}}
