# YouTube upload sheet · Episode 04: Refs, HEAD and the reflog

| | File (in this folder) |
|---|---|
| Video | `out/04-refs.mp4` (1920x1080, 8:04, Fish voice, no burned-in subtitles: captions come from the .srt) |
| Thumbnail | `thumbnails/final.png` (v3, "Deleted? Not really.") |
| Captions | `captions/04-refs.en.srt` (181 captions, same timing as the video) |
| Chapters | `youtube-chapters.txt` (also pasted in the description below) |

## Settings
- **Audience:** No, it's not made for kids.
- **Category:** Science & Technology. **Language / caption language:** English.
- **Subtitles:** upload the `.srt` under *Subtitles → Upload file → With timing*.
- **Altered or synthetic content:** **No.** The narration is an AI clone of your own voice reading your own script, which YouTube lists as not needing disclosure ("Cloning one's own voice to create voice overs or dubs", https://support.google.com/youtube/answer/14328491). The visuals are animated diagrams, not realistic footage. Ticking Yes is optional and does not affect reach or monetization.
- **Paid promotion:** No. **License:** Standard YouTube. **Comments:** On (pin the comment below).
- **Playlist:** "How Git Works" (after episode 03).
- **End screen:** link episode 03 as "previous", and the playlist.

## Title
```
Git: Under the Hood #4 | Refs, HEAD & the Reflog (Why Almost Nothing Is Lost)
```
Alternatives:
- `A Git Branch Is a 41-Byte File: Refs, HEAD and Detached HEAD`
- `Undo git reset --hard: How the Reflog Saves Your Commits`

## Description
```
A repository full of objects named by 40-character hashes would be unusable on its own. In episode 4 of How Git Works we look at refs, the names git puts on commits, and the reflog, the safety net that makes almost every mistake recoverable.

In this video:
• A branch is a file: 40 hex characters and a newline, 41 bytes
• Why creating a branch is almost free
• HEAD: a pointer to a pointer (a symbolic ref)
• What "committing on a branch" really means
• Detached HEAD, and why it isn't broken
• Lightweight vs annotated tags
• Remote-tracking refs and the fetch refspec, piece by piece
• git for-each-ref: branches, tags and remotes are all just refs
• packed-refs, and the newer reftable format (git 2.45)
• Losing two commits with git reset --hard, and finding them with git fsck
• The reflog, and the one-command rescue: git reset --hard HEAD@{1}
• Recovering a deleted branch
• How long the safety net lasts: 90 days, 30 days, then two weeks
• What the reflog can't save: it's local, and only covers commits

Every hash and command output on screen is real, from a scripted demo repository (git 2.56.1) that you can rebuild yourself.

Chapters
0:00 Welcome
0:25 A branch is a file
0:48 Creating a branch
1:09 HEAD
1:32 Switching and committing
1:56 Detached HEAD
2:22 Two kinds of tag
2:50 Remote-tracking refs
3:14 Refspecs
3:39 Every ref at once
4:03 packed-refs
4:30 reftable
4:58 Oops
5:19 Unreachable
5:43 The reflog
6:06 The rescue
6:26 A deleted branch
6:48 How long is forever?
7:13 What the reflog is not
7:36 Recap

Previous: episode 3, The index. Next: episode 5, how git actually calculates a diff.

Sources
Reflog: https://git-scm.com/docs/git-reflog
Expiry defaults (gc.reflogExpire, gc.reflogExpireUnreachable, gc.pruneExpire): https://git-scm.com/docs/git-config
packed-refs: https://git-scm.com/docs/git-pack-refs
reftable backend (git 2.45.0 release notes): https://github.com/git/git/blob/master/Documentation/RelNotes/2.45.0.adoc

#git #programming #softwareengineering
```

## Tags
```
git, git internals, how git works, git refs, git branch, git HEAD, detached HEAD, git reflog, undo git reset, git reset hard, recover deleted branch, git tags, annotated tag, remote tracking branch, refspec, packed-refs, reftable, git fsck, version control, git under the hood, git explained, git tutorial, .git folder
```

## Pinned comment
```
Lost commits after a bad reset? Run `git reflog`, find where HEAD was, then `git reset --hard HEAD@{1}` (or whichever entry you need). The full rescue is at 6:06. What's the worst git mistake the reflog has saved you from?
```
