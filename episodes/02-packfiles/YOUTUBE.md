# YouTube upload sheet · Episode 02: Packfiles

| | File (in this folder) |
|---|---|
| Video | `out/02-packfiles.mp4` (1920x1080, 8:51, Fish voice, no burned-in subtitles: captions come from the .srt) |
| Thumbnail | `thumbnails/ep02-final.png` ("Git: under the hood", 25× smaller) |
| Captions | `captions/02-packfiles.en.srt` (same timing as the video) |
| Chapters | `youtube-chapters.txt` (also pasted in the description below) |

## Settings
- **Audience:** No, it's not made for kids.
- **Category:** Science & Technology. **Language / caption language:** English.
- **Subtitles:** upload the `.srt` under *Subtitles → Upload file → With timing*.
- **Altered or synthetic content:** **No.** The narration is an AI clone of your own voice reading your own script, which YouTube lists as not needing disclosure ("Cloning one's own voice to create voice overs or dubs", https://support.google.com/youtube/answer/14328491). The visuals are animated diagrams, not realistic footage. Ticking Yes is optional and does not affect reach or monetization.
- **Paid promotion:** No. **License:** Standard YouTube. **Comments:** On (pin the comment below).
- **Playlist:** "How Git Works" (after episode 01).
- **End screen:** link episode 01 as "previous", and the playlist.

## Title
```
Git: Under the Hood #2 | Packfiles (How Git Makes 40 Versions Take 76 KB)
```
Alternatives:
- `How git gc Shrinks Your Repo: Packfiles, Deltas and Binary Search`
- `Why Your Git Repo Isn't Enormous: Inside Packfiles`

## Description
```
Git stores every version of every file as a whole object. So why isn't every repository enormous? In episode 2 of How Git Works we commit one 3,000-row file forty times, run git gc, and watch 121 loose objects (1.88 MiB) become a single 76 KiB packfile, with nothing lost.

In this video:
• The loose-object bill: zlib alone only gets about 2× per file
• What git gc really does (mostly tidying, not deleting)
• Inside .git/objects/pack: the .pack, .idx and .rev files
• The pack header, byte by byte: PACK, version 2, 121 objects
• Delta compression: copy and insert instructions
• A real 80,060-byte file stored in 44 bytes on disk
• Why git stores the newest version whole and older ones as deltas
• Delta chains, the window of 10 and the depth limit of 50
• The .idx fan-out table and binary search: any of 121 objects in 7 steps
• The reverse index and the commit-graph file
• When git gc --auto kicks in (6,700 loose objects, 50 packs)
• Partial clone with --filter=blob:none: 80 objects and 12 KiB

Every number and command output on screen is real, from a scripted demo repository (git 2.56.1) that you can rebuild yourself.

Chapters
0:00 Welcome
0:25 Forty versions of one file
0:51 The loose-object bill
1:21 Enter git gc
1:48 The numbers
2:10 Inside the pack folder
2:38 The pack header
3:04 Deltas
3:35 Forty-four bytes
4:00 Backwards on purpose
4:24 Delta chains
4:47 Choosing a base
5:14 The index file
5:44 Binary search
6:10 At scale
6:26 The reverse index
6:50 The commit graph
7:16 When gc runs
7:40 Packs on the wire
7:59 Partial clone
8:22 Recap

Previous: episode 1, Hashing and objects. Next: episode 3, the index, and what git add really does.

Sources
Pack and index format: https://git-scm.com/docs/gitformat-pack
gc.auto, gc.autoPackLimit, gc.writeCommitGraph: https://git-scm.com/docs/git-config
pack.window and pack.depth defaults: https://git-scm.com/docs/git-config
Reverse index enabled by default (git 2.41): https://github.com/git/git/tree/master/Documentation/RelNotes

#git #programming #softwareengineering
```

## Tags
```
git, git internals, how git works, git packfiles, git gc, git garbage collection, delta compression, git pack, git idx, git verify-pack, git count-objects, binary search, fan-out table, commit graph, partial clone, git clone filter, blob:none, zlib, version control, git under the hood, git explained, git tutorial, .git folder, git storage, repository size
```

## Pinned comment
```
Try it on your own repo: run `git count-objects -vH`, then `git gc`, then `git count-objects -vH` again. How much did yours shrink? (Ours: 1.88 MiB of loose objects became a 76 KiB pack.) The 44-byte delta is at 3:35.
```
