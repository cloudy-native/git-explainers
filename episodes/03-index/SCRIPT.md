# How Git Works 03: The index

Long-form explainer, 1920x1080, silent draft 1 (2026-11-26): captions only, no voice yet.
Every hash, byte and output comes from demo/ep03.py (git 2.56.1). Outside facts carry their source under the scene heading.

## s01 · Ep 03 · How Git Works
> Title card and the series line; "you are here" moves from 02 to 03.
> Source: series plan.
Welcome back to How Git Works. So far we have met the object store, where every version lives as a blob, a tree or a commit, packed tightly together. But you never write objects by hand. Between your files and your next commit sits one more piece, the one people find most confusing. This is episode three: the index, also called the staging area.

## s02 · Ep 03 · Three trees
> Three columns: HEAD, the index, the working tree. One file, greet.py, the same in all three.
> Source: demo ep03 first commit; Pro Git "Reset Demystified" (the three trees).
At any moment git is juggling three versions of your project. HEAD is the last commit, the snapshot you started from. The working tree is the files on your disk, the ones your editor changes. And in between sits the index: the snapshot you are preparing for your next commit. Right after a commit, all three agree. Our file greet dot py has the same blob in every column.

## s03 · Ep 03 · Edit a file
> The working tree cell flips to a new version; git status shows " M".
> Source: demo status_modified, v2_line.
Now edit greet dot py: capitalise hello and add a comma. Only the working tree changes. HEAD and the index still hold the old version. Git status shows a space and then an M: the first column is about the index, and it is unchanged, the second column is about the working tree, and it is modified.

## s04 · Ep 03 · git add
> The index cell flips to the new blob ac4b817; status shows "M ".
> Source: demo index_blob, status_staged.
Run git add. Two things happen. Git hashes the file and writes it into the object store as a new blob, right away, before any commit. Then it updates the index entry for greet dot py to point at that blob. Status now shows M and then a space: the index differs from HEAD, and the working tree matches the index. That is all staging is: writing a blob, and pointing the index at it.

## s05 · Ep 03 · Three different versions
> Edit again: HEAD, index and working tree all hold different blobs. Status "MM", and both sections of git status.
> Source: demo head_blob, index_blob, wt_blob, status_mm, status_long.
Edit the file once more, switching to an f string, and now all three trees disagree. HEAD has the original, the index has the staged version, the working tree has the newest. Status shows M M, and the long form lists the same file twice: once under changes to be committed, once under changes not staged. If you commit now, you get the staged version, not what is in your editor.

## s06 · Ep 03 · Two diffs
> git diff compares index to working tree; git diff --cached compares HEAD to index.
> Source: demo diff_wt, diff_cached.
That explains git's two diffs. Plain git diff compares the index with the working tree: what you have changed but not staged. Git diff dash dash cached, also spelled dash dash staged, compares HEAD with the index: what your next commit would contain. Same file, two different questions, two different answers.

## s07 · Ep 03 · The index is a file
> .git/index in a hexdump: DIRC, version 2, 2 entries. 190 bytes in all.
> Source: demo index_head_hex, index_bytes, index_entries. Format: gitformat-index documentation.
The index is a single binary file, dot git slash index. Ours is one hundred ninety bytes. It starts with four letters, D I R C, short for directory cache, its original name. Then a version number, two, and the number of entries, two: one for README dot md, one for greet dot py. After that come the entries themselves, sorted by path, and a checksum at the end.

## s08 · Ep 03 · An entry
> git ls-files --stage: mode, blob hash, stage number, path.
> Source: demo ls_stage.
Git ls-files dash dash stage prints the entries in a readable form. Each one has a mode, the blob hash, a stage number, and a path. Look closely and it is almost a tree object, but flat: every file in the whole project, with its full path, in one list. When you commit, git turns this flat list into the nested trees we met in episode one.

## s09 · Ep 03 · The stat cache
> ls-files --debug: ctime, mtime, dev, ino, uid, size. Compare stat data first; hash only when it changed.
> Source: demo ls_debug (real file-system values on the demo machine); gitformat-index.
Each entry also stores facts from the file system: when the file last changed, its size, its inode number and a few more. Git ls-files dash dash debug shows them. This is the secret to a fast git status. Hashing every file on every status would be slow in a big project. Instead git asks the operating system for each file's details, and if they match what the index remembers, it trusts that the file has not changed, without reading a byte.

## s10 · Ep 03 · Racy git
> A file edited in the same second the index was written: same timestamp, different content. Git re-checks those.
> Source: git Documentation/technical/racy-git.
There is a catch, with a wonderful name: racy git. Timestamps have limited precision. If you edit a file in the very same instant git writes the index, the timestamp can match even though the content changed. Git guards against this. Any entry whose timestamp is not clearly older than the index file itself is treated as suspicious, and its content is actually compared. Correctness first, speed second.

## s11 · Ep 03 · What git status does
> Two comparisons: HEAD tree vs index (staged), index vs working tree (not staged), plus untracked files.
> Source: git-status documentation.
So here is what git status really does. First it compares the HEAD tree with the index: those are changes to be committed. Then it compares the index with the working tree, using the stat cache to skip unchanged files: those are changes not staged. Finally it lists files in the working tree that the index does not know at all: the untracked files.

## s12 · Ep 03 · What git commit does
> commit = write-tree (index -> trees) + commit-tree + move the branch. The working tree is never read.
> Source: git-write-tree, git-commit-tree documentation.
And git commit? It takes the index, exactly as it is, and writes it out as tree objects, which is the plumbing command git write-tree. It wraps the top tree in a commit with HEAD as the parent, and moves your branch to it. Notice what it does not do: it never looks at your working tree. That is why a change you forgot to stage is not in the commit.

## s13 · Ep 03 · Staging part of a file
> add -p on two hunks: yes to the typo fix, no to the half-finished idea. Status MM.
> Source: demo addp_out, addp_cached, addp_wt, addp_status.
Because the index is its own snapshot, you can stage part of a file. Git add dash p walks through your changes hunk by hunk. Here a file has two separate edits: a typo fix near the top, and a half finished idea near the bottom. Answer yes to the first and no to the second. The index now holds the fixed typo only, the idea stays in your working tree, and your next commit is clean.

## s14 · Ep 03 · Unstaging
> git restore --staged: "M " becomes " M". The edit stays.
> Source: demo restore_before, restore_after.
Changed your mind? Git restore dash dash staged copies the version from HEAD back into the index, leaving your working tree alone. The status goes from M space to space M. Nothing is lost: the edit is still in your file, it is just no longer staged.

## s15 · Ep 03 · Reset, three ways
> A grid: which of HEAD, index and working tree each reset mode changes.
> Source: git-reset documentation.
Which brings us to git reset, the command with the scariest reputation. Reset moves your branch to another commit, and then optionally copies that commit into the other two trees. Dash dash soft moves the branch and stops. Dash dash mixed, the default, also resets the index. Dash dash hard also overwrites the working tree. Three modes, one rule: how far down the three trees the reset reaches.

## s16 · Ep 03 · reset --soft
> Two commits, v1 and v2; reset --soft HEAD~1: the branch moves, v2 stays staged.
> Source: demo reset_soft_before, reset_soft_log, reset_soft_status, reset_soft_index.
Let's try each one on a repository with two commits, v one and v two. Reset dash dash soft to the commit before. The log now ends at v one. But the index and working tree still contain v two, so status shows it as staged, ready to commit again. This is the classic way to squash or redo your last commit.

## s17 · Ep 03 · reset --mixed
> The same start; reset --mixed: the branch and the index move, v2 stays in the working tree only.
> Source: demo reset_mixed_status, reset_mixed_index, reset_mixed_file.
Same starting point, now dash dash mixed. The branch moves back to v one and the index is reset to v one as well. Your file on disk still says v two, so status shows it as modified but not staged. Your work is safe, just unstaged.

## s18 · Ep 03 · reset --hard
> reset --hard: all three trees hold v1. Status clean. Uncommitted work would be gone.
> Source: demo reset_hard_status, reset_hard_file.
And dash dash hard. Branch, index and working tree all go back to v one, and status is clean. This is the one mode that can really destroy work: anything in your working tree that was never committed or staged is overwritten. The commit v two itself is not gone, though. As we will see next episode, git still remembers it.

## s19 · Ep 03 · The index during a merge
> A conflict: ls-files --stage shows stages 1, 2 and 3 for one path; status UU.
> Source: demo merge_out, conflict_stage, conflict_status.
One last trick. Remember the stage number in every index entry? Normally it is zero. During a merge conflict the index holds three versions of the same path at once: stage one is the common ancestor, stage two is your side, and stage three is theirs. Status shows U U, unmerged. When you resolve the conflict and run git add, those three entries collapse back into one at stage zero. More on that in episode six.

## s20 · Ep 03 · Recap
> HEAD, index, working tree; add writes blobs; status compares; commit writes trees; reset reaches 1, 2 or 3 trees.
> Source: this episode.
So the index is not a mysterious holding pen. It is a file: a flat, sorted list of paths and blob hashes, plus a stat cache that makes status fast. Git add writes blobs and points the index at them. Git commit turns the index into trees. And reset simply decides how many of the three trees to rewrite. Next time, episode four: refs, HEAD and the reflog, and why almost nothing in git is ever really lost.
