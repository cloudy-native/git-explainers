# YouTube upload sheet

## Episode 01: Hashing and objects

| | File |
|---|---|
| Video | `episodes/01-objects/out/01-objects.mp4` (1920x1080, 13:39, Fish voice, subtitles burned in) |
| Thumbnail | `episodes/01-objects/thumbnails/final.png` ("Git: under the hood") |
| Captions | `episodes/01-objects/captions/01-objects.en.srt` (298 captions, same timing as the video) |

### Settings
- **Audience:** No, it's not made for kids.
- **Category:** Science & Technology. **Language / caption language:** English.
- **Subtitles:** episode 01 has subtitles burned into the picture, so **don't upload the `.srt`** (viewers who switch on CC would see two sets). Episodes 02 onward are rendered clean and do get the `.srt`.
- **Altered or synthetic content:** **No.** The narration is an AI clone of your own voice reading your own script, which YouTube lists as not needing disclosure ("Cloning one's own voice to create voice overs or dubs", https://support.google.com/youtube/answer/14328491). The visuals are animated diagrams, not realistic footage. Ticking Yes is optional and does not affect reach or monetization.
- **Paid promotion:** No. **License:** Standard YouTube. **Comments:** On (pin the comment below).
- **Playlist:** create **"How Git Works"** and add it.

### Title
```
Git: Under the Hood #1 | Hashing & Objects (What's Really Inside .git)
```
Alternatives:
- `How Git Really Stores Your Code: Hashes, Blobs, Trees and Commits`
- `What git commit Actually Does: Inside the .git Folder`

### Description
```
Every git command you know (add, commit, merge, rebase) sits on top of a surprisingly simple idea: a content-addressed database. In this first episode of How Git Works we open the .git folder and go all the way down to the bytes.

In this video:
• What a hash function is, and why git uses SHA-1 (and now SHA-256)
• The 2017 SHAttered collision, and how git responded (git 2.13 and 2.29)
• Why "echo hello | git hash-object" doesn't match sha1sum: the hidden header
• Content-addressable storage: the name of every object is its own hash
• Inside .git/objects: the two-character folders and zlib-compressed files
• How short a hash can get before git says "fatal: Not a valid object name"
• Blobs, trees, commits and annotated tags, byte by byte
• Why renaming a file costs almost nothing
• Building a commit by hand with plumbing commands
• The empty blob and empty tree, the same in every repository

Every hash and every command output on screen is real, from a scripted demo repository (git 2.56.1) that you can rebuild yourself.

Chapters
0:00 Welcome: the series
0:32 Hash functions
1:05 SHA-1
1:34 Collisions
2:17 git hash-object
2:47 The header
3:17 Content addressing
3:43 Writing an object
4:42 Inside an object file
5:12 git cat-file
5:42 How short can a hash get?
6:16 Blobs
6:41 Trees
8:09 Commits
9:01 Parents
9:25 The chain of hashes
9:53 The rename, explained
10:49 A commit by hand
11:18 Porcelain and plumbing
11:44 Tags
12:14 Famous hashes
12:40 SHA-256
13:09 Recap

Next in the series: Packfiles, or how git squeezes years of history into a surprisingly small space.

Sources
SHAttered: https://shattered.io
Git release notes 2.13.0 and 2.29.0: https://github.com/git/git/tree/master/Documentation/RelNotes
Pro Git, Git Internals: https://git-scm.com/book/en/v2/Git-Internals-Plumbing-and-Porcelain

#git #programming #softwareengineering
```

### Tags
```
git, git internals, how git works, git tutorial, git objects, git hash, sha-1, sha-256, sha1 collision, shattered, content addressable storage, git blob, git tree, git commit, git tag, .git folder, git cat-file, git hash-object, git plumbing, git porcelain, zlib, merkle tree, version control, git explained, git under the hood
```

### Pinned comment
```
Try it yourself: run `echo hello | git hash-object --stdin` and you'll get ce013625030ba8dba906f756967f9e9ca394464a, on any machine, any day. Then ask why `echo hello | sha1sum` disagrees (answer at 2:47). What git command would you like taken apart next?
```
