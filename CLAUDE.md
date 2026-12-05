# How Git Works: working rules

Read README.md and STYLE.md first.

- Words live only in each episode's SCRIPT.md. Visual cues ("at") must be words that occur in the scene's narration.
- Every hash, byte and command output on screen comes from a demo script (demo/*.py -> demo/out/*.json) via {{key}}.
  Never type a hash by hand. Illustrative visuals are labelled on screen (e.g. "ILLUSTRATIVE PATHS").
- Outside facts (dates, versions, figures) carry their source under the scene heading, and get checked before narration.
- Drafts (`"draft": true`) are silent; no narration until the user approves the script and the new voice exists.
- The user previews with `npx hyperframes preview`; do not render MP4s unless asked.
- Generated files (compositions/, index.html, youtube-chapters.txt) are not edited by hand.
- Do not use rm -rf in episode folders; write snapshots to a new out/snap-* folder instead.
- Run `npx --yes hyperframes@0.9.101 check` after changes; it must show 0 errors. Look at snapshots before calling it done.
