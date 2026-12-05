#!/usr/bin/env python3
"""Render an episode in short spans (render --start/--end), join them losslessly, then add the narration with tools/mux.py.
A fallback for long renders that stall on a busy machine.   python3 -I tools/chunk_render.py episodes/03-index [span_seconds]"""
import json
import re
import subprocess
import sys
from pathlib import Path

EP = Path(sys.argv[1]).resolve()
SPAN = float(sys.argv[2]) if len(sys.argv) > 2 else 60
HF = "hyperframes@0.9.101"
total = float(re.search(r'data-composition-id="main" data-start="0" data-duration="([0-9.]+)"', (EP / "index.html").read_text()).group(1))
parts, t, k = [], 0.0, 0
CH = EP / "out" / "chunks"
CH.mkdir(parents=True, exist_ok=True)
while t < total - 0.01:
    done = sorted(CH.glob(f"seg-{t:07.2f}-*.mp4"))
    if done and done[0].stat().st_size > 0:  # resume: this span was rendered before (any length)
        parts.append(done[0])
        t = float(done[0].stem.split("-")[2])
        print(f"seg {done[0].name} already done", flush=True)
        continue
    end = min(total, t + SPAN)
    out = CH / f"seg-{t:07.2f}-{end:07.2f}.mp4"
    for attempt in range(5):
        r = subprocess.run(["npx", "--yes", HF, "render", "--start", f"{t:.3f}", "--end", f"{end:.3f}", "--output", str(out)], cwd=EP,
                           capture_output=True, text=True)
        if r.returncode == 0:
            break
        print(f"  {t:.1f}-{end:.1f} attempt {attempt + 1} failed, retrying", flush=True)
    else:
        raise SystemExit(f"{t:.1f}-{end:.1f} failed 5 times:\n{r.stdout[-800:]}")
    print(f"seg {out.name} done", flush=True)
    parts.append(out)
    t = end
lst = EP / "out" / "chunks" / "list.txt"
lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
pic = EP / "out" / f"{EP.name}-picture.mp4"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(pic)], check=True)
print("joined", pic.name)
subprocess.run([sys.executable, "-I", str(Path(__file__).parent / "mux.py"), str(EP), f"out/{pic.name}", f"out/{EP.name}.mp4"], check=True)
