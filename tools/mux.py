#!/usr/bin/env python3
"""Mix an episode's narration with ffmpeg and mux it onto a picture-only render (a fallback when the renderer's own
audio step stalls).   python3 -I tools/mux.py episodes/03-index out/03-index-picture.mp4 out/03-index.mp4

Reads the narration clip times from a normal build's index.html (data-start of each vo-* audio tag)."""
import re
import subprocess
import sys
from pathlib import Path

EP = Path(sys.argv[1]).resolve()
pic, out = EP / sys.argv[2], EP / sys.argv[3]
idx = (EP / "out" / "index.audio.html").read_text()
clips = re.findall(r'<audio id="vo-[^"]+" class="clip" data-start="([0-9.]+)"[^>]*src="([^"]+)"', idx)
if not clips:
    raise SystemExit("no narration clips found in index.audio.html")
args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(pic)]
for _, src in clips:
    args += ["-i", str(EP / src)]
parts = [f"[{k + 1}:a]adelay={int(float(t) * 1000)}:all=1[a{k}]" for k, (t, _) in enumerate(clips)]
mix = "".join(f"[a{k}]" for k in range(len(clips))) + f"amix=inputs={len(clips)}:normalize=0:dropout_transition=0,apad[aout]"  # pad, so -shortest ends at the picture, not the last word
args += ["-filter_complex", ";".join(parts + [mix]), "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac_at" if sys.platform == "darwin" else "aac", "-b:a", "192k", "-shortest", str(out)]
subprocess.run(args, check=True)
print(f"muxed {len(clips)} narration clips onto {pic.name} -> {out.relative_to(EP)}")
