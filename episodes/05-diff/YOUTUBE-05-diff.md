# YouTube upload sheet · Episode 05: Diff algorithms

| | File (in this folder) |
|---|---|
| Video | `out/05-diff.mp4` (1920x1080, 9:21, Fish voice, no burned-in subtitles: captions come from the .srt) |
| Thumbnail | `thumbnails/final.png` (v2, "Shortest ≠ clearest.") |
| Captions | `captions/05-diff.en.srt` (202 captions, same timing as the video) |
| Chapters | `youtube-chapters.txt` (also pasted in the description below) |

## Settings
- **Audience:** No, it's not made for kids.
- **Category:** Science & Technology. **Language / caption language:** English.
- **Subtitles:** upload the `.srt` under *Subtitles → Upload file → With timing*.
- **Altered or synthetic content:** **No.** The narration is an AI clone of your own voice reading your own script, which YouTube lists as not needing disclosure ("Cloning one's own voice to create voice overs or dubs", https://support.google.com/youtube/answer/14328491). The visuals are animated diagrams, not realistic footage. Ticking Yes is optional and does not affect reach or monetization.
- **Paid promotion:** No. **License:** Standard YouTube. **Comments:** On (pin the comment below).
- **Playlist:** "How Git Works" (after episode 04).
- **End screen:** link episode 04 as "previous", and the playlist.

## Title
```
Git: Under the Hood #5 | Diff Algorithms (Myers, Patience & Histogram)
```
Alternatives:
- `How git diff Actually Works: The Myers Algorithm, Step by Step`
- `Shortest Isn't Clearest: Why Git Has Four Diff Algorithms`

## Description
```
Git stores whole snapshots, never changes. So where do the red and green lines of git diff come from? In episode 5 of How Git Works we watch git calculate a diff from scratch, and see why there is more than one right answer.

In this video:
• Snapshots, not diffs: every diff is calculated on demand
• A diff as an edit script: keep, delete, insert
• Eugene Myers' edit graph (1986): a walk across a grid
• The greedy search, one edit at a time, on Myers' own example
• Snakes: why the work grows with the size of the change, not the file
• Checking the answer with git diff --no-index
• Reading a hunk header: @@ -13,7 +13,7 @@ and the function name
• Short but wrong: a minimal diff that interleaves two functions
• Patience diff (Bram Cohen): anchor on lines that appear exactly once
• Histogram diff (from JGit): anchor on the rarest lines
• Myers, minimal, patience, histogram, and the diff.algorithm setting
• Sliders and the indent heuristic (default since git 2.14)
• --word-diff for prose and long lines
• How git skips unchanged subtrees by hash (6 trees, 3 opened)
• Rename detection by similarity (68% vs the default 50% threshold)
• Binary files, and why deltas for storage aren't diffs for people

Every hash and command output on screen is real, from a scripted demo repository (git 2.56.1) that you can rebuild yourself.

Chapters
0:00 Welcome
0:25 Snapshots, not diffs
0:50 What a diff is
1:19 The edit graph
1:49 Myers: one edit at a time
2:19 Snakes are free
2:44 Checking with git
3:10 Reading a hunk
3:40 Short but wrong
4:10 Patience
4:40 Same size, better story
5:09 Histogram
5:40 Four algorithms
6:04 Sliders
6:31 The indent heuristic
6:57 Word diff
7:23 Which files changed?
7:52 Renames
8:24 Binary files
8:49 Recap

Previous: episode 4, Refs, HEAD and the reflog. Next: episode 6, merge, where git has to combine two diffs at once.

Sources
Eugene W. Myers, "An O(ND) Difference Algorithm and Its Variations", Algorithmica 1 (1986): https://doi.org/10.1007/BF01840446
git diff algorithms and options: https://git-scm.com/docs/git-diff
Rename detection (default threshold 50%): https://git-scm.com/docs/gitdiffcore
--patience (git 1.6.2): https://github.com/git/git/blob/master/Documentation/RelNotes/1.6.2.adoc
--histogram (git 1.7.7): https://github.com/git/git/blob/master/Documentation/RelNotes/1.7.7.adoc
Indent heuristic on by default (git 2.14.0): https://github.com/git/git/blob/master/Documentation/RelNotes/2.14.0.adoc

#git #programming #softwareengineering
```

## Tags
```
git, git internals, how git works, git diff, diff algorithm, myers diff, myers algorithm, patience diff, histogram diff, edit graph, longest common subsequence, diff-algorithm, indent heuristic, word diff, rename detection, git diff --stat, unified diff, hunk header, version control, git under the hood, git explained, git tutorial, algorithms
```

## Pinned comment
```
Try it on your own repo: `git diff --diff-algorithm=histogram` (or set it for good with `git config --global diff.algorithm histogram`). Same number of changed lines, often a much clearer story. The before-and-after is at 3:40. Which algorithm do you use?
```
