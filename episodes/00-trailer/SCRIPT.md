# How Git Works: the trailer

Series trailer, 1920x1080, silent draft 1 (2026-11-26). Fast, light, one idea per scene.
Audience: developers who use git every day and have never opened the .git folder.
Every hash on screen comes from demo/ep01.py (git 2.56.1, fixed author and dates), via demo/out/ep01.json.

## s00 · git init
> Intro: the series as a brand new repository. git init, HEAD points at main, and main does not exist yet.
> Source: design/branch_merge.py (git init, cat .git/HEAD and git log in the empty series repo).
Every git repository starts the same way: git init. You get a dot git folder, and a file called HEAD that points at a branch called main. Ask for the log, and git refuses. There are no commits yet, so main does not even exist. This series starts there too: an empty repository, and nine episodes still to write.

## s01 · Git, from the inside
> Cold open: a terminal types a real commit. The question lands.
> Source: demo/ep01.py first commit (c1).
You have typed git commit thousands of times. A line scrolls past, something like main, two e a three nine e one, First commit, and you move on. But what actually happened? Where did your files go, what is that string of letters, and why does git never seem to lose anything? This series opens the hood, all the way down to the bytes.

## s02 · A key-value store
> The core idea: content in, hash out. The same five letters always give the same forty characters.
> Source: echo hello | git hash-object --stdin.
Here is the secret. Underneath, git is a simple key-value store. You hand it some content, and it hands back a key: a forty character fingerprint called a hash, computed from the content itself. Feed it the word hello and you get c e zero one three six, every time, on every machine on earth. Change one character and the hash changes completely. Same content, same key. That one idea is the foundation of everything else.

## s03 · Four kinds of object
> The four object types as cards, each in its colour.
> Source: git cat-file -t on the demo objects.
Git stores just four kinds of object. A blob holds the bytes of one file, and nothing else, not even its name. A tree is a directory listing: names, modes, and the hashes of the blobs and trees inside it. A commit points at one tree, the snapshot, plus its parent commits, an author, and a message. And a tag gives a commit a permanent, annotated name. That is the whole data model.

## s04 · A commit is a snapshot
> The first demo commit taken apart: commit -> tree -> two blobs, with real hashes.
> Source: git cat-file -p on c1 and t1.
Take a real commit apart. Its body names a tree. The tree lists two entries: README dot md, and hello dot py, each pointing at a blob. The blobs hold the actual text. So a commit is not a diff. It is a complete snapshot of the project, and because every link is a hash, changing any byte anywhere would change every hash above it.

## s05 · History is a graph
> Two commits linked child to parent; main glides forward; a rename reuses the same blob.
> Source: demo c1 -> c2 (rename hello.py to greet.py).
Make a second commit and it records its parent. Chain them together and you get history: a graph where every commit points back to the one before. Rename hello dot py, and git does not copy anything. The new tree simply points at the very same blob under a new name. Unchanged files cost nothing, which is why a repository with years of history can stay surprisingly small.

## s06 · Branches are names
> The refs folder: main is a 41-byte file holding a commit hash.
> Source: .git/refs/heads/main in the demo repo.
So what is a branch? Open the dot git folder and look in refs, heads. There is a file called main. Inside it is a single line: the hash of the latest commit, forty characters and a newline. That is all a branch is, a name that points at a commit. When you commit, git writes the new hash into that file, and the branch moves forward.

## s07 · The road map
> The series as a track of stations: objects, packfiles, index, refs, diff, merge, rebase, worktrees, the wire, plus the history special.
> Source: series plan.
Everything you do in git is built on those pieces. Over this series we will go layer by layer. Objects and hashing. Packfiles, and how git compresses everything. The index, the staging area. Refs and the reflog, your safety net. How diffs are actually calculated. Merge, and rebase, and what really separates them. Worktrees and stash. And finally what travels over the wire when you push.

## s08 · Open the box
> Outro: a terminal lists .git; the series title.
> Source: ls .git in the demo repo.
And there is a special on how we got here, from the nineteen seventies to today. No magic, no hand waving: real repositories, real hashes, and every command on screen is one you can run yourself. Let's open the box.

## s09 · The first commit
> Outro: the trailer is the series' root commit; main and HEAD land on it; episode one branches off.
> Source: design/branch_merge.py (root commit of the series repo).
Every repository needs a first commit, and this trailer is ours. Main and HEAD now point at something real. Next, episode one branches off: objects and hashing, where all of these hashes come from.
