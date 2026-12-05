# How Git Works 04: Refs, HEAD and the reflog

Long-form explainer, 1920x1080, silent draft 1 (2026-11-26): captions only, no voice yet.
Every hash, file and output comes from demo/ep04.py (git 2.56.1). Outside facts carry their source under the scene heading.

## s01 · Ep 04 · How Git Works
> Title card and the series line; "you are here" moves from 03 to 04.
> Source: series plan.
Welcome back to How Git Works. We have seen how git stores content, packs it, and stages it. But a repository full of objects named by forty character hashes would be unusable on its own. Nobody remembers hashes. This is episode four: refs, the names git puts on commits, and the reflog, the safety net that makes almost every mistake recoverable.

## s02 · Ep 04 · A branch is a file
> refs/heads/main: one line, a commit hash and a newline, 41 bytes.
> Source: demo ref_main, ref_main_bytes, main_log.
Here is a small repository with three commits on main. Open dot git, refs, heads, and there is a file called main. Inside is one line: the hash of the latest commit, forty characters plus a newline, forty one bytes in all. That is the whole branch. Not a copy of anything, not a list of commits. Just a name, pointing at one commit.

## s03 · Ep 04 · Creating a branch
> git branch feature writes one more 41-byte file with the same hash.
> Source: demo ref_feature, heads_ls.
So creating a branch is almost free. Git branch feature writes one new file, refs heads feature, containing the same hash as main. Two names, one commit. No files are copied and no history is duplicated, which is why git users make branches for everything, even a five minute experiment.

## s04 · Ep 04 · HEAD
> .git/HEAD: "ref: refs/heads/main", a pointer to a pointer. symbolic-ref.
> Source: demo head_file, symbolic_ref.
Then how does git know which branch you are on? That is the job of HEAD, a file directly inside dot git. Usually it does not contain a hash at all. It says ref colon refs heads main: a pointer to a pointer. Git calls this a symbolic ref. HEAD names your current branch, and the branch names the commit.

## s05 · Ep 04 · Switching and committing
> switch feature: HEAD now names feature. Commit: only the feature file changes; main stays.
> Source: demo head_on_feature, ref_feature_after, c4.
Switch to feature, and the only change to HEAD is its text: it now says refs heads feature. Make a commit, add dark mode, and git writes the new commit, then updates the branch that HEAD names. The feature file now holds the new hash. Main does not move. That is all it means to commit on a branch: the branch you are on follows your new commit.

## s06 · Ep 04 · Detached HEAD
> switch --detach: HEAD holds a raw hash. Commits made here belong to no branch.
> Source: demo head_detached, status_detached.
Now the famous warning: detached HEAD. Switch directly to an older commit, and HEAD stops naming a branch. It holds a raw commit hash instead. Git status says HEAD detached at eight six three one. Nothing is broken. You can look around, build, even commit. But new commits made here belong to no branch, so once you switch away, nothing points at them except the reflog.

## s07 · Ep 04 · Two kinds of tag
> Lightweight tag: a ref straight to a commit. Annotated tag: a ref to a tag object, which points at the commit.
> Source: demo tag_light_type, tag_annot_type, tag_annot_file, tag_annot_peeled.
Tags are refs too, in refs slash tags. A lightweight tag is exactly like a branch that never moves: a file holding a commit hash. Ask git the type of what v zero point one points at, and it says commit. An annotated tag is different. Its ref points at a tag object, the fourth object type from episode one, with a tagger, a date and a message. That object then points at the commit.

## s08 · Ep 04 · Remote-tracking refs
> After a push and fetch: refs/remotes/origin/main and friends. Read-only bookmarks of the other side.
> Source: demo remote_branches, remote_ref_file.
Push to a remote called origin and fetch back, and a new family of refs appears under refs slash remotes slash origin. These are remote-tracking refs: git's memory of where the branches on origin were the last time you talked to it. You never commit to them directly. A fetch updates them, and your own branches are compared against them, which is how git can say you are two commits ahead.

## s09 · Ep 04 · Refspecs
> The fetch refspec: +refs/heads/*:refs/remotes/origin/*, piece by piece.
> Source: demo refspec.
The rule that maps one to the other lives in your config, as a refspec. Plus refs heads star, colon, refs remotes origin star. Read it as: take every branch on the remote, and store it locally under refs remotes origin, with the same name. The plus means update it even if the remote branch was rewritten. Change the refspec and you change what a fetch brings home.

## s10 · Ep 04 · Every ref at once
> git for-each-ref: branches, remote-tracking refs and tags, with object type.
> Source: demo for_each_ref.
Git for each ref lists them all: two local branches, three remote-tracking refs, and two tags. Notice the types. Every ref points at a commit, except the annotated tag, which points at a tag object. Branches, tags and remotes are not different kinds of thing inside git. They are all refs, in different folders, following different conventions.

## s11 · Ep 04 · packed-refs
> pack-refs --all: the loose ref files move into one text file, .git/packed-refs.
> Source: demo packed_refs, heads_ls_after_pack.
A repository with thousands of tags would mean thousands of tiny files. So, like objects, refs get packed. Git pack refs, which git gc also runs, moves them into a single text file called packed refs: one line per ref, a hash and a name. The refs heads folder is now empty, but every branch still works. Git checks for a loose file first, then the packed file.

## s12 · Ep 04 · reftable
> A repository with --ref-format=reftable: a reftable/ folder of binary tables instead of files.
> Source: demo reftable_ls, reftable_files, reftable_format; git RelNotes 2.45.0 (reftable backend).
Files and one big text file work well, until a repository has hundreds of thousands of refs and many writers. Since version two point forty five, git can store refs in a newer format called reftable. Create a repository with ref format reftable, and instead of files under refs you get a reftable folder of compact, sorted binary tables, which can be updated atomically. The commands you type do not change at all.

## s13 · Ep 04 · Oops
> A fresh repository with three commits; reset --hard HEAD~2. The log shows one commit.
> Source: demo before_reset, after_reset (repository ep04-oops: no remote, no tags).
Now the part that saves careers. Here is a fresh repository with three commits, no remote and no tags. Someone runs reset dash dash hard, two commits back. Git log now shows only the first commit. Add login and add logout seem to be gone, and nothing on any branch points at them.

## s14 · Ep 04 · Unreachable
> fsck --unreachable --no-reflogs: two commits, two trees, two blobs, all still in the object store.
> Source: demo fsck_unreach.
But remember episode one: objects are never modified or removed by a reset. Ask git fsck for unreachable objects, ignoring the reflog, and there they are. Two commits, two trees, and two blobs, sitting in the object store, still perfectly intact. They are not referenced by any branch or tag. But they are not deleted either.

## s15 · Ep 04 · The reflog
> git reflog: every position HEAD has been, newest first: commit, commit, commit, reset.
> Source: demo reflog, reflog_file_line.
And here is how to find them. Every time HEAD or a branch moves, git appends a line to a log in dot git slash logs: the old hash, the new hash, who, when, and why. This is the reflog. Git reflog shows it newest first. The reset is at the top, and right below it, at HEAD at one, is the commit we just lost: add logout.

## s16 · Ep 04 · The rescue
> reset --hard HEAD@{1}: the branch jumps back; all three commits return.
> Source: demo after_rescue, reflog_after.
So the fix is one command. Reset dash dash hard to HEAD at one, meaning where HEAD was one move ago. The branch jumps back, and git log shows all three commits again. Even the rescue is recorded: the reflog now has a new top entry saying reset, moving to HEAD at one. You can undo the undo.

## s17 · Ep 04 · A deleted branch
> Delete the feature branch in the main demo; its last commit still shows in the reflog.
> Source: demo branch_deleted, reflog_feature.
The same works for a deleted branch. Back in our first repository, delete feature with a capital D, which forces it even though its work was never merged. The branch is gone from git branch. But the reflog for HEAD still remembers committing add dark mode while you were on it. Create a new branch at that hash, and the work is back.

## s18 · Ep 04 · How long is forever?
> Expiry: reflog entries 90 days, unreachable ones 30 days, then gc prunes objects older than 2 weeks.
> Source: git-config gc.reflogExpire (90 days), gc.reflogExpireUnreachable (30 days), gc.pruneExpire (2.weeks.ago).
This safety net is not forever. By default, reflog entries expire after ninety days, and entries for commits that are no longer on any branch expire after thirty. Once nothing, not even the reflog, points at an object, the next git gc may delete it, but only if it is also older than two weeks. So you have weeks, not seconds, to notice a mistake.

## s19 · Ep 04 · What the reflog is not
> The reflog is local: never pushed, never cloned. Uncommitted work was never in it.
> Source: git-reflog documentation.
Two limits are worth knowing. The reflog is local to your repository: it is never pushed, and a fresh clone starts with an empty one. And it only records commits. Changes you never committed or staged were never objects, so a reset dash dash hard over uncommitted work cannot be undone this way. Commit early, and git will protect you.

## s20 · Ep 04 · Recap
> Refs are files (or tables) holding hashes; HEAD names a branch; the reflog records every move. Next: diffs.
> Source: this episode.
So, refs are just names: tiny files, or lines in packed refs, or entries in a reftable, each holding a hash. HEAD names the branch you are on, and the branch names a commit. Tags and remote-tracking refs are the same idea in other folders. And because every move is written to the reflog, almost nothing is ever lost. Next time, episode five: how git actually calculates a diff.
