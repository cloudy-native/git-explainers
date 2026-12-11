# YouTube upload sheet · Episode 03: The index

| | File (in this folder) |
|---|---|
| Video | `out/03-index.mp4` (1920x1080, 8:13, Fish voice, no burned-in subtitles: captions come from the .srt) |
| Thumbnail | `thumbnails/final.png` (v3, "Staged means stored.") |
| Captions | `captions/03-index.en.srt` (188 captions, same timing as the video) |
| Chapters | `youtube-chapters.txt` (also pasted in the description below) |

## Settings
- **Audience:** No, it's not made for kids.
- **Category:** Science & Technology. **Language / caption language:** English.
- **Subtitles:** upload the `.srt` under *Subtitles → Upload file → With timing*.
- **Altered or synthetic content:** **No.** The narration is an AI clone of your own voice reading your own script, which YouTube lists as not needing disclosure ("Cloning one's own voice to create voice overs or dubs", https://support.google.com/youtube/answer/14328491). The visuals are animated diagrams, not realistic footage. Ticking Yes is optional and does not affect reach or monetization.
- **Paid promotion:** No. **License:** Standard YouTube. **Comments:** On (pin the comment below).
- **Playlist:** "How Git Works" (after episode 02).
- **End screen:** link episode 02 as "previous", and the playlist.

## Title
```
Git: Under the Hood #3 | The Index (What git add Really Does)
```
Alternatives:
- `The Staging Area Explained: HEAD, the Index and the Working Tree`
- `git reset --soft vs --mixed vs --hard: The Three Trees of Git`

## Description
```
Between the files on your disk and your next commit sits the piece of git people find most confusing: the index, also called the staging area. In episode 3 of How Git Works we open .git/index byte by byte and see exactly what git add, git status, git commit and git reset do to it.

In this video:
• The three trees: HEAD, the index and the working tree
• What git add really does: write a blob now, point the index at it
• One file, three versions: reading " M", "M " and "MM" in git status
• git diff vs git diff --cached (--staged): two different questions
• Inside .git/index: DIRC, version 2, and a 190-byte file
• git ls-files --stage: a flat, sorted tree of the whole project
• The stat cache: why git status doesn't hash every file
• Racy git: when a timestamp can't be trusted
• What git status and git commit actually compare and write
• Staging part of a file with git add -p, and unstaging with git restore --staged
• git reset --soft, --mixed and --hard: how many of the three trees each one rewrites
• The index during a merge conflict: stages 1, 2 and 3

Every hash and command output on screen is real, from a scripted demo repository (git 2.56.1) that you can rebuild yourself.

Chapters
0:00 Welcome
0:23 Three trees
0:47 Edit a file
1:08 git add
1:36 Three different versions
2:02 Two diffs
2:24 The index is a file
2:51 An entry
3:16 The stat cache
3:46 Racy git
4:13 What git status does
4:36 What git commit does
5:00 Staging part of a file
5:26 Unstaging
5:43 Reset, three ways
6:11 reset --soft
6:34 reset --mixed
6:51 reset --hard
7:14 The index during a merge
7:43 Recap

Previous: episode 2, Packfiles. Next: episode 4, refs, HEAD and the reflog, and why almost nothing in git is ever really lost.

Sources
Index file format: https://git-scm.com/docs/gitformat-index
Racy git: https://git-scm.com/docs/racy-git
git reset modes: https://git-scm.com/docs/git-reset
The three trees (Pro Git, Reset Demystified): https://git-scm.com/book/en/v2/Git-Tools-Reset-Demystified

#git #programming #softwareengineering
```

## Tags
```
git, git internals, how git works, git index, staging area, git add, git status, git commit, git reset, git reset hard, git reset soft, git reset mixed, git diff cached, git add -p, git restore staged, git ls-files, racy git, three trees, merge conflict, version control, git under the hood, git explained, git tutorial, .git folder
```

## Pinned comment
```
Try it: edit a file, git add it, then edit it again and run `git status --short`. You'll see MM: three different versions of one file at once (1:36). Then try `git diff` and `git diff --cached` and see which version each one compares.
```
