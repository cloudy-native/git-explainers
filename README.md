# How Git Works (explainer series)

Videos about git internals, built with HyperFrames on the same pipeline as AlphaReversi-Explainer
(script -> scene specs -> HyperFrames compositions; narration added later with whisper-aligned timing).
Plan: https://claude.ai/artifact/1aNZVezhiKAQ4aAXvCg6C4

```
brand/style.css        the "Plumbing" look (see STYLE.md)
brand/voice.json       voice provider and pronunciations (a new, chippier voice clone is coming)
demo/ep01.py           builds the example repo for the trailer + episode 1 and captures every hash/output
demo/out/ep01.json     the captured facts; scenes use them as {{key}} (build stops on an unknown key)
tools/build.py         episode -> compositions/*.html + index.html (+ youtube-chapters.txt)
tools/dsl.py           general scene elements (statement, text, chip, strip, box, arrow, flow, cards, list, table, bars, stat, code, media, camera, bgword, clear)
tools/gitels.py        git elements: hash (decode), object, term, files, dag (+ ref pills, lift), marker, swap (flip-card states), matrix (three trees),
                       hexdump, delta (copy/insert bands), bsearch, assemble (scatter -> pack), split (tilt cards)
tools/epkit.py         shared pieces for make_scenes.py (series line with 'you are here')
tools/cues.py          lists visual cues missing from the narration
tools/narrate.py       TTS + word timing (refuses drafts)
tools/new-episode.sh   scaffold:  tools/new-episode.sh 02-packfiles [vertical]
episodes/<name>/       SCRIPT.md (all words), episode.json, scenes/<id>.json; compositions/ and index.html are generated
```

## Episodes

| | format | length | status |
| --- | --- | --- | --- |
| 00-trailer | landscape | 3:32 | draft 1, silent |
| 01-objects | landscape | 13:39 | narrated (Fish clone), rendered to out/01-objects.mp4; thumbnail thumbnails/final.png |
| 01-short-rename | vertical | 0:39 | draft 1, silent |
| 02-packfiles | landscape | 8:51 | narrated (Fish clone), rendered to out/02-packfiles.mp4 + .en.srt; thumbnail thumbnails/ep02-final.png |
| 03-index | landscape | 8:13 | narrated (Fish clone), rendered clean to out/03-index.mp4 (no burned-in subtitles; upload captions/03-index.en.srt); thumbnail thumbnails/final.png (v3); a captioned cut is kept in out-cc-20261205; picture rendered in pieces (tools/chunk_render.py) and narration added with tools/mux.py; upload sheet YOUTUBE-03-index.md |
| 04-refs | landscape | 8:04 | narrated (Fish clone), rendered clean to out/04-refs.mp4 (no burned-in subtitles; upload captions/04-refs.en.srt); thumbnail thumbnails/final.png (v3); upload sheet YOUTUBE-04-refs.md |
| 05-diff | landscape | 9:21 | narrated (Fish clone), rendered clean to out/05-diff.mp4 (no burned-in subtitles; upload captions/05-diff.en.srt); facts from demo/ep05.py; thumbnail thumbnails/final.png (v2 "Shortest ≠ clearest."); rendered with tools/chunk_render.py; upload sheet YOUTUBE-05-diff.md |
| 99-history | landscape | 10:03 | special "How did we get here?", draft 1, captions only; era openers are split-flap boards (registry block, one copy per scene via tools/epkit.flap) |

Episodes 02 onward are generated: `python3 -I demo/epNN.py`, then `python3 -I episodes/NN-name/make_scenes.py`, then build.
Thumbnails: `python3 -I tools/thumbs.py episodes/01-objects [id-prefix]`.
Narration: `python3 -I tools/narrate.py episodes/NN-name` (Fish clone 6213fa0a…, same as whambam-explainer; .env is a symlink, never opened).

## Work loop

```bash
python3 -I demo/ep01.py                               # only when the demo repo changes
python3 -I tools/build.py episodes/01-objects         # after any SCRIPT.md / scenes change
python3 -I tools/cues.py episodes/01-objects
cd episodes/01-objects && npx --yes hyperframes@0.9.101 preview      # watch it (no render needed)
npx --yes hyperframes@0.9.101 check
```

Timing is estimated at 2.6 words/s until narration exists; then scene lengths follow the real voice.
