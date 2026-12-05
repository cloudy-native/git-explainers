# House style: "Plumbing"

Asked for on 2026-11-26: light and airy, fast paced, lots of illustrations from real code and file names,
HyperFrames animations used liberally but never gratuitously; easy on the eyes late at night.

## Look
- Dim paper ground `#e5dfd2` with a faint dot grid (never white); soft ink `#2e323c` (never black). No bright flashes.
- One colour per git object type, everywhere: blob amber `#8a5a08`, tree teal `#11655f`, commit vermilion `#a83a22`,
  tag violet `#6a52b0`, ref blue `#2a5e88`; muted `#625b4f`. All text colours pass 4.5:1 on the paper.
- Inter for words, JetBrains Mono for hashes, paths and terminals, Playfair Display italic for the one emphasised word (`*word*`).
- Signature elements: typed object cards with a coloured tab; 40-char hashes with the short prefix bold;
  light terminals that type real commands; file trees that grow; the commit graph as a metro map with gliding ref pills.

## Motion (registry rules used)
- **hacker-flip-3d decode**: hashes resolve out of hex noise.
- **rail**: cards slide in on a track and stop hard (expo.out); **spring-pop-entrance** for chips and commits.
- **svg-path-draw**: parent links and arrows draw themselves; **css-marker-patterns**: hand-drawn circles, underlines, boxes.
- **kinetic-center-build**: statements build word by word; **yt-camera-move**: at most one punch-in per scene.
- **counting-dynamic-scale** for numbers; **depth-of-field** step back between beats; **mk-emphasis-type** background word, very faint.
- Every motion follows the narration (cues are spoken words). Shorts open on their question, clean from frame 0 (no whip-in).
