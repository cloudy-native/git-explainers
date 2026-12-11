# How Git Works 05: Diff algorithms

Long-form explainer, 1920x1080, silent draft 1 (2026-12-05): captions burned in, no voiceover (this episode only, at the user's request).
Every hash, file and output comes from demo/ep05.py (git 2.56.1). Outside facts carry their source under the scene heading.

## s01 · Ep 05 · Diffs
> Title card; the episode-05 branch leaves main.
> Source: series plan.
Welcome back to How Git Works. So far we have seen objects, packfiles, the index and refs. Every one of them stores whole snapshots. Yet the command you probably run most is git diff, and it shows changes, line by line, in red and green. Where do those come from? This is episode five: how git calculates a diff, and why there is more than one right answer.

## s02 · Ep 05 · Snapshots, not diffs
> Two commits of greet.py: two whole blobs. The diff is computed on demand from the two.
> Source: demo show_blob_old, show_blob_new, blob_old, blob_new, diff_greet_body.
Here is a file in two commits. Ask git for each version and you get two complete blobs, each with its own hash. Nowhere in the repository is there a record saying line two changed. Git never stores that. Every time you ask, it takes the two versions and works out the difference from scratch. A diff is not data. It is an answer to a question, calculated on demand.

## s03 · Ep 05 · What a diff is
> Old ABCABBA, new CBABAC. A diff is an edit script: keep, delete, insert. Shortest = keep the most.
> Source: demo my_a, my_b, my_lcs; Myers, Algorithmica 1(2):251-266, 1986 (doi 10.1007/BF01840446).
To see the problem clearly, shrink the lines down to single letters. The old file is A B C A B B A. The new one is C B A B A C. A diff is an edit script: which lines to keep, which to delete and which to insert. The useful one is the shortest. And keeping the most lines means changing the fewest. Here the longest run both files share, in order, is C A B A: four lines kept.

## s04 · Ep 05 · The edit graph
> The edit graph: old along the top, new down the side. Right deletes, down inserts, diagonals are free.
> Source: Myers 1986, the edit graph.
In nineteen eighty six, Eugene Myers turned this into a walk across a grid. Put the old file along the top and the new file down the side. Start in the top left corner. A step right deletes an old line. A step down inserts a new line. Wherever the two letters match, there is a diagonal, and a diagonal costs nothing: that line is kept. Reach the bottom right corner using as few right and down steps as possible, and you have the shortest diff.

## s05 · Ep 05 · Myers: one edit at a time
> Furthest-reaching points for D = 0 to 5; the frontier spreads diagonal by diagonal until it hits the corner.
> Source: demo my_frontier (Myers' greedy algorithm, run in demo/ep05.py on his own example).
Myers' trick is to search by number of edits. With zero edits, how far can you get? Then with one, then two. Each round, from every point you reached, try one step right or one step down, then slide down every diagonal you can for free. Keep only the point that got furthest on each diagonal. Round after round the frontier spreads, and the first round that touches the corner is the answer. For our letters that is round five: five edits.

## s06 · Ep 05 · Snakes are free
> The path: deletes in red, inserts in blue, diagonal runs (snakes) in green. 4 kept, 3 deleted, 2 inserted.
> Source: demo my_path, my_lcs.
Trace back from the corner and there is the path. Two deletions, a run of matches, an insertion, more matches, and so on. Myers called those diagonal runs snakes, and they are why the algorithm is fast on real files: most lines do not change, so most of the walk is sliding down snakes for free. The work grows with the size of the change, not the size of the file.

## s07 · Ep 05 · Checking with git
> git diff --no-index on the letter files: five changed lines, same count, a different but equally short script.
> Source: demo my_git_hunk, my_git_changes.
Now give the same two files to git. The result has five changed lines, exactly as Myers predicts. But look closely: it is not quite the same script we traced. Git's own code searches from both ends at once and breaks ties its own way. When several edit scripts are equally short, which one you see depends on those choices. Remember that. It is about to matter.

## s08 · Ep 05 · Reading a hunk
> A one-line change in cli.py: the @@ header, three lines of context, and the function name git adds.
> Source: demo hunk_cli, hunk_cli_header.
First, how to read real output. Each block of changes is a hunk. The header says minus thirteen comma seven, plus thirteen comma seven: seven lines starting at line thirteen in the old file, seven at line thirteen in the new. Git shows three unchanged lines of context on each side, so a patch can find its place even if the file has moved a little. And after the header, git adds the nearest line above that looks like a function, so you know where you are.

## s09 · Ep 05 · Short but wrong
> A real C change (add fib, remove fact): Myers matches braces and blank lines, interleaving two functions. 21 changed lines.
> Source: demo c_myers, c_myers_changes (the classic frobnitz example).
Here is where shortest goes wrong. In this C file, someone added a function called fib near the top, deleted the function fact, and trimmed one print line. Ask for the plain Myers diff and you get this: minus lines and plus lines shuffled together, as if frobnitz had turned into fib, line by line. Myers found the braces and blank lines that the two versions share, and matched them. Twenty one changed lines. Technically minimal. Practically unreadable.

## s10 · Ep 05 · Patience
> Patience diff: lines that appear exactly once in each file become anchors; keep the longest run in order; recurse.
> Source: demo c_unique_common, c_anchors, c_anchor_pairs; Bram Cohen, patience diff (Bazaar, 2006); git 1.6.2 release notes (--patience).
Bram Cohen, the creator of BitTorrent, suggested a different starting point, called patience diff. Ignore the common lines like braces at first. Look only for lines that appear exactly once in the old file and exactly once in the new one. Those are distinctive, so they are probably the same line. Here there are eight. Keep the longest run of them that stays in the same order on both sides, seven anchors, then diff the gaps between anchors the same way.

## s11 · Ep 05 · Same size, better story
> Patience output: fib added as one block, fact removed as one block, one printf removed. Still 21 changed lines.
> Source: demo c_patience, c_patience_changes, c_myers_changes.
The result tells the story a person would tell. Fib appears as one solid green block. Fact disappears as one red block. Frobnitz loses a single line. And here is the twist: it is also twenty one changed lines, exactly as many as Myers. Both are minimal. Myers just picked a different one of the shortest scripts, and that one happened to be ugly. Git has offered patience since version one point six point two.

## s12 · Ep 05 · Histogram
> Histogram diff: count how often each line occurs; anchor on the rarest. Same output here as patience.
> Source: demo c_line_counts, c_histogram; JGit HistogramDiff (Shawn Pearce); git 1.7.7 release notes (--histogram); git-diff docs (extends patience to low-occurrence common elements).
Histogram diff came from JGit, the Java implementation of git, and reached git itself in version one point seven point seven. It extends patience. Instead of insisting on lines that appear exactly once, it counts how often each line occurs and anchors on the rarest ones, even if they appear twice. Braces and blank lines appear six times each, so they make poor anchors. On our C file, histogram gives the same readable answer as patience.

## s13 · Ep 05 · Four algorithms
> --diff-algorithm=myers | minimal | patience | histogram on frob.c; set a default with diff.algorithm.
> Source: demo c_myers_stat, c_minimal_changes, c_patience_changes, c_histogram_changes; git-config diff.algorithm.
So git has four algorithms behind one flag. Myers is the default. Minimal is Myers that tries harder to find the smallest diff, at some cost in speed. Patience and histogram aim for readability. All four report twenty one changed lines for this file. If you prefer one, set diff dot algorithm in your config, and every diff, log and show will use it.

## s14 · Ep 05 · Sliders
> Adding one route to a list: the plus block can slide up or down; without help it starts with the wrong brace.
> Source: demo slider_raw (--no-indent-heuristic).
Even with one algorithm there is a smaller choice left. Here someone added a blog route to a list. The new block repeats the same shape as its neighbours, so it can slide: start it one line earlier or one line later, and the diff is just as short. Without help, git puts it here, beginning halfway through the old entry and ending halfway through the new one. Correct, but it reads as though someone split an entry in two.

## s15 · Ep 05 · The indent heuristic
> Default since git 2.14: score each slide position by indentation and blank lines; the block now starts at its own brace.
> Source: demo slider_indent; git 2.14.0 release notes (indent heuristic is the default; diff.indentHeuristic opts out; added in 2.11).
So since version two point fourteen, git slides each block to the position that looks most natural. It scores every position by indentation and blank lines, and prefers to start and end a block at the edges of a structure. Now the new entry begins at its own opening brace and ends at its own closing one. The heuristic arrived in version two point eleven and became the default once nobody complained.

## s16 · Ep 05 · Word diff
> Line diff vs --word-diff on a README sentence: the same algorithm run over words instead of lines.
> Source: demo word_line, word_diff.
Lines are not the only unit. Change two phrases in one sentence of a readme, and a normal diff deletes the whole line and adds it back. Ask for word diff instead, and git runs the same machinery over words. Friendly becomes cheerful. The world becomes anyone you name. Everything else is untouched. For prose, documentation and long lines, it is far easier to read.

## s17 · Ep 05 · Which files changed?
> Commit 1 vs commit 2: compare root trees by hash, descend only where hashes differ. 6 trees, 3 opened.
> Source: demo tree_paths, tree_changed, tree_same, tree_count, tree_changed_count, file_count, diff_raw.
Before any lines get compared, git has to find which files changed. This is where episode one pays off. Git compares the two root trees. Where a subtree has the same hash on both sides, everything inside it is identical, so git skips it without opening it. Here, out of six trees, only three differ, and they lead straight to the one file that changed out of nineteen. A diff of a huge project with a small change is fast for exactly this reason.

## s18 · Ep 05 · Renames
> git mv + edit: the commit stores a delete and an add; diff -M pairs them at 68% similarity. Default threshold 50%.
> Source: demo rename_status, rename_hdr, rename_off, rename_heavy; gitdiffcore docs (rename threshold 50% by default).
Git also has no idea what a rename is. Move greet dot py to hello dot py and edit one line, and the trees simply lose one path and gain another. When you ask for a diff, git pairs up deleted and added files and measures how similar their contents are. Sixty eight percent similar is above the default threshold of fifty, so git reports a rename. Rewrite the file heavily under a new name and the similarity drops: it is shown as a delete and an add.

## s19 · Ep 05 · Binary files
> A binary change: no lines to compare; diff reports that they differ, --stat shows the byte sizes.
> Source: demo bin_diff, bin_stat.
And some files have no lines at all. Change an image and git does not try to show you its bytes. It notices binary content and says binary files differ, and stat gives the sizes before and after. Inside the packfile, as we saw in episode two, those blobs may still be stored as compact deltas. Deltas for storage and diffs for people are separate machinery.

## s20 · Ep 05 · Recap
> Snapshots stored, diffs computed; Myers by default, patience and histogram for readability; heuristics, renames, trees. Next: merge.
> Source: this episode.
So, git stores snapshots and calculates every diff on demand. Myers finds a shortest edit script by walking the edit graph one edit at a time. When several are equally short, patience and histogram anchor on rare lines to pick the one a person would write, and the indent heuristic slides blocks into place. Trees with equal hashes are skipped, and renames are guessed from similarity. Next time, episode six: merge, where git has to combine two diffs at once.
