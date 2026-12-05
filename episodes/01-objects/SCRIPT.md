# How Git Works 01: Hashing and objects

Long-form explainer, 1920x1080, silent draft 1 (2026-11-26). Target 15 minutes at a brisk pace.
Audience: developers who use git daily and have never opened .git. Every term explained the first time.
Every hash, byte and command output on screen comes from demo/ep01.py (git 2.56.1, fixed author and dates),
read from demo/out/ep01.json. Outside facts carry their source under the scene heading.

## s01 · Ep 01 · How Git Works
> Title card, the series' purpose, the series map as a metro line; "you are here" lands on episode 01.
> Source: series plan (https://claude.ai/artifact/1aNZVezhiKAQ4aAXvCg6C4).
Welcome to How Git Works. This series takes git apart layer by layer, from the bytes on disk all the way up to merge, rebase and worktrees. The goal is simple: no more magic. When git does something surprising, you will know exactly why. There are nine episodes. Objects, packfiles, the index, refs, diffs, merge, rebase, worktrees, and the wire, plus a special on how version control got here. This is episode one: hashing and objects, the foundation everything else stands on.

## s02 · Ep 01 · Fingerprints for data
> What a hash function is: any input, fixed-size output, same in same out, tiny change big difference.
> Source: general definition; examples computed with Python hashlib in demo/ep01.py.
Start with a hash function. It takes any amount of data, a word, a photo, a whole film, and boils it down to a short fixed-size number called a hash, or digest. Three properties matter. It is deterministic: the same input always gives the same hash. It is fast to compute. And it scatters: change a single bit of the input and roughly half the bits of the output flip, so similar inputs give completely unrelated hashes. Think of it as a fingerprint for data.

## s03 · Ep 01 · SHA-1 and forty characters
> 160 bits shown as 40 hex digits; 4 bits per digit; how many values.
> Source: SHA-1 digest length 160 bits (FIPS 180-4). 2^160 = 1.46e48.
Git uses a hash function called SHA one. Its output is one hundred sixty bits. Written in hexadecimal, where each digit from zero to f carries four bits, that is exactly forty characters. That is the string you see everywhere in git. How many different values are there? Two to the power one hundred sixty, about one point four six times ten to the forty eight. For comparison, there are around ten to the fifty atoms in the whole Earth.

## s04 · Ep 01 · Collisions
> Pigeonhole, birthday bound, SHAttered 2017, git's hardened SHA-1 and SHA-256.
> Source (checked 2026-11-26): shattered.io (CWI Amsterdam and Google, 23 Feb 2017, "roughly nine quintillion SHA-1 computations"); git RelNotes 2.13.0 ("detect attempt to create collisions" SHA-1 by Marc Stevens and Dan Shumow, "integrated and made the default"); git RelNotes 2.29.0 ("final leg of SHA-256 transition", marked experimental).
Two different inputs with the same hash are called a collision. They must exist, because there are infinitely many inputs and only finitely many hashes. The question is whether anyone can find one. In February twenty seventeen, researchers at Google and CWI Amsterdam published the first real SHA one collision, two different PDF files, after about nine quintillion hash computations. Git responded within months: version two point thirteen made a hardened SHA one, which detects that attack, the default. And version two point twenty nine completed an option to use SHA two fifty six instead. We will come back to that at the end.

## s05 · Ep 01 · Ask git for a hash
> hash-object on "hello", then sha1sum on the same bytes: two different answers.
> Source: demo hello_hash, hello_plain_sha1.
Let's ask git directly. The command git hash-object takes some content and prints its hash. Pipe in the word hello, with its newline, and git answers c e zero one three six. Now hash the very same six bytes with an ordinary SHA one tool. You get f five seven two, a completely different answer. Same bytes, same algorithm, different hash. So git must be hashing something more than just your content.

## s06 · Ep 01 · The header
> The bytes git really hashes: "blob 6\0hello\n". Header pieces labelled.
> Source: demo hello_header_sha1 (asserted equal to hello_hash).
It is. Before hashing, git puts a small header in front of the content: the object type, which here is blob, a space, the length of the content in bytes, which is six, and then a single zero byte as a separator. Hash blob, space, six, zero byte, hello, and you get exactly c e zero one three six. The header means a blob and a tree can never share a hash by accident, and it lets git check that an object is complete when it reads it back.

## s07 · Ep 01 · Content addressing
> Key-value store: the name of an object IS its hash. Store, look up, dedupe.
> Source: Pro Git, "Git Internals - Git Objects".
This is the core idea, and it has a name: content-addressable storage. In most systems you choose where to put data and then look it up by that name. In git, the name is computed from the data itself. Store some content and you get its hash. Ask for that hash and you get the content back. If two files anywhere in your project have identical bytes, they get the same hash, so git stores them exactly once.

## s08 · Ep 01 · Writing an object
> hash-object -w: a new file appears under objects/ce/.
> Source: demo hello_dir, hello_file.
Add dash w, for write, and git actually stores the object. Look inside the dot git folder, in objects. A new directory has appeared, named c e, the first two characters of the hash. Inside it is a file named with the other thirty eight. That file is the object. Every piece of content git has ever stored for you lives in here as one of these files, named by its fingerprint.

## s09 · Ep 01 · Why two characters?
> Fan-out: 256 possible directories; the demo repo's directories.
> Source: demo object_dirs.
Why split off the first two characters? Speed and sanity. A big project has millions of objects, and many filesystems slow to a crawl with millions of files in one directory. Two hex characters give two hundred fifty six possible subdirectories, which spreads the files evenly, because hashes are uniformly random. Our little demo repository already uses eleven of them. Later we will see that git packs most objects into larger files anyway, but the fan-out idea comes back again and again.

## s10 · Ep 01 · Inside the file
> The raw bytes: zlib header 78 01, then inflate to "blob 15\0print('hello')".
> Source: demo hellopy_zlib_hex, hellopy_inflated (hello.py blob read straight from disk).
Open one of those files and it looks like noise. That is because every object is compressed with zlib, the same compression used in zip files and PNG images. The first two bytes, seven eight and zero one, are zlib's signature. Inflate it, and the noise turns into something readable: the header, blob fifteen, the zero byte, and then the contents of hello dot py. That is all an object is on disk: a header plus content, compressed.

## s11 · Ep 01 · Reading objects back
> cat-file -t and -p: type and pretty-print, with short hashes.
> Source: demo hellopy_type, hellopy_cat, short_default.
You never need to inflate files by hand. The command git cat-file reads any object. Dash t tells you its type. Dash p pretty-prints its contents. And you rarely need all forty characters: git accepts any prefix that is unique in your repository, usually seven characters, which is why you see short hashes like b three seven six c nine nine everywhere. In a huge project git simply shows a few more characters to stay unambiguous.

## s11b · Ep 01 · How short can a hash get?
> Shorten one id a character at a time until git refuses. Two real blobs found by search share five hex digits.
> Source: demo amb_a, amb_b, amb_out7..amb_out3 (separate repository demo/build/ep01-ambiguous).
So how short can you go? Let's find out. Here are two blobs, note six eighty and note fifteen fifty nine, whose hashes happen to share their first five characters. Ask for the first one with seven characters, and git finds it. Six, still fine. Now five. Git stops: the short object ID is ambiguous, here are the candidates, fatal, not a valid object name. Four is no better. And at three characters git refuses outright, because it never accepts fewer than four, however few objects you have.

## s12 · Ep 01 · A blob has no name
> The blob card: bytes only. Same bytes in two paths -> one object.
> Source: demo hellopy blob.
Here is the first surprise. A blob stores the contents of a file, and nothing else. Not its name, not its folder, not its permissions, not when it was changed. Just bytes. So where do file names live? Not in the blob, and that is exactly why a rename is free. The blob does not change when the name does. We need a second kind of object to hold the names.

## s13 · Ep 01 · Trees
> A tree object: mode, type, hash, name per line. Modes explained.
> Source: demo t1_cat; mode list from git's tree format (100644, 100755, 120000, 040000, 160000).
That object is a tree. A tree is a directory listing. Each line has a mode, a type, a hash, and a name. Our first tree has two lines: README dot md and hello dot py, each pointing at its blob. The mode is borrowed from Unix. One zero zero six four four is a normal file. One zero zero seven five five is executable. One two zero zero zero zero is a symbolic link. And zero four zero zero zero zero means the entry is itself another tree, a subdirectory.

## s14 · Ep 01 · Trees all the way down
> Nested trees: the root tree points at subtrees; the whole project is one tree hash.
> Source: tree format; illustrative project layout labelled.
Because a tree can point at other trees, a whole project, however deep, becomes one tree at the top. Its hash depends on the hashes of everything inside it. Change one file deep in a subfolder, and its blob gets a new hash, so its folder's tree changes, and its parent, all the way up to the root. Folders where nothing changed keep their old hashes and are simply reused. One forty character string pins down the entire state of the project.

## s15 · Ep 01 · Raw tree bytes
> The real bytes of a tree entry: text mode and name, zero byte, then 20 raw bytes of hash.
> Source: demo t1_header, t1_entry_text, t1_entry_hex.
At the very lowest level, cat-file is being kind to us. Inside the real tree object, each entry is the mode and name as text, then a zero byte, then the hash not as forty characters but as twenty raw bytes. Here is the README entry, byte for byte. Our whole first tree is just seventy three bytes. Compact, and very fast for git to walk.

## s16 · Ep 01 · Commits
> The commit object as text: tree, author, committer, blank line, message.
> Source: demo c1_cat, c1_time.
Now the third object, the commit. Print one and it is plain text. The first line names a tree, the snapshot of the whole project. Then the author, with an email and a timestamp, which is seconds since nineteen seventy plus a time zone. Then the committer. Then a blank line, and the message. That is it. Everything git log shows you comes from objects like this one.

## s17 · Ep 01 · Author and committer
> Two identities: who wrote it, who applied it. When they differ.
> Source: git-commit-tree documentation.
Why two names? The author is the person who wrote the change. The committer is whoever last applied it to a repository. Usually they are the same person, but when you cherry-pick, rebase, or apply someone's emailed patch, the author stays and the committer becomes you, with a new timestamp. This matters later, because those dates are part of the hash. Change the committer time and you get a different commit.

## s18 · Ep 01 · Parents make history
> The second commit has a parent line. Root commit has none. Merges have two.
> Source: demo c2_cat.
Our second commit has one more line: parent, followed by the hash of the first commit. That single line is what turns snapshots into history. Follow the parents back and you walk the whole story. The very first commit has no parent, which is why git called it the root commit. And a merge commit, as we will see in episode six, simply has two parent lines.

## s19 · Ep 01 · The chain of hashes
> Merkle structure: commit -> tree -> blobs, hashes nested. Tamper with a byte, everything above changes.
> Source: demo c2, t2, blobs.
Put it together. A commit's hash covers its tree's hash, which covers every blob and subtree, and also its parent's hash, which covers the parent's tree and its parent, all the way back to the root. This structure is called a Merkle tree, or here a Merkle graph. The consequence is powerful: if one byte anywhere in history changes, every hash after it changes. A commit hash is a fingerprint of the entire history behind it.

## s20 · Ep 01 · The rename, explained
> Back to the cold open: tree 1 and tree 2 point at the same blob b376c99. Only the name changed.
> Source: demo t1_cat, t2_cat, c2_commit_out.
Now the rename makes sense. Compare our two trees. In the first, the name hello dot py points at blob b three seven six. In the second, the name greet dot py points at the very same blob. Git wrote a new tree, a few dozen bytes, and a new commit, and reused the content entirely. And that rename message, one hundred percent? Git never stored a rename at all. It worked it out afterwards by comparing the trees, which is a story for episode five.

## s21 · Ep 01 · Counting objects
> count-objects: 7 objects after two commits. The tally: 2 commits, 2 trees, 3 blobs.
> Source: demo object_count, before the hand-made commit and tag.
Let's count. After two commits, git count-objects reports seven objects. Two commits. Two trees. And three blobs: the first README, the second README, and the one blob that hello dot py and greet dot py share. Every object is written once and never modified. Objects are immutable, so a new version of anything means a new object with a new hash.

## s22 · Ep 01 · A commit by hand
> Plumbing only: hash-object -w, mktree, commit-tree, update-ref. Real output.
> Source: demo hand_blob, hand_tree, hand_commit, log_by_hand.
To prove there is no magic, let's build a commit without git commit. First, hash-object dash w stores a blob. Next, git mktree builds a tree from a line naming that blob note dot txt. Then git commit-tree wraps the tree in a commit, with our latest commit as its parent and a message. Finally update-ref points a branch at it. Run git log on that branch, and there it is, made by hand, sitting on top of our history.

## s23 · Ep 01 · Porcelain and plumbing
> Two layers of commands: porcelain (add, commit, log) built on plumbing (hash-object, cat-file, mktree).
> Source: git(1) manual, "High-level commands" and "Low-level commands".
Git's own manual splits its commands into two layers, and the names come from bathrooms. Porcelain is the polished part you touch: add, commit, log, status. Plumbing is the pipework underneath: hash-object, cat-file, mktree, commit-tree, update-ref. Every porcelain command is built out of plumbing like what we just did. Once you know the plumbing, the porcelain stops being mysterious.

## s24 · Ep 01 · Annotated tags
> The tag object: object, type, tag name, tagger, message. A permanent label with its own hash.
> Source: demo tag_cat, tag_hash.
The fourth and last object type is the tag. An annotated tag is a small object that points at another object, usually a commit, and adds a name, a tagger with a date, and a message, which can also carry a cryptographic signature. Here is ours, v one point zero, pointing at our second commit. It has its own hash, starting a five zero three. A lightweight tag, by contrast, is not an object at all, just a name, which we will meet in episode four.

## s25 · Ep 01 · Famous hashes
> The empty blob e69de29 and the empty tree 4b825dc: the same in every repository on earth.
> Source: demo empty_blob, empty_tree.
Because hashes depend only on content, some are the same in every repository in the world. The empty file always hashes to e six nine d e two nine. The empty tree, a directory with nothing in it, is always four b eight two five d c. You will spot these in diffs and scripts. Git even uses the empty tree to show what the very first commit added: it compares it against nothing at all.

## s26 · Ep 01 · Beyond SHA-1
> SHA-256 repositories: the same "hello" now hashes to 64 characters. Same design, longer names.
> Source: demo hello_sha256 (git init --object-format=sha256); git 2.29 release notes.
Remember that collision? Git's answer for the long term is a new object format. Create a repository with object format SHA two fifty six, hash the same hello, and you get sixty four characters instead of forty. Everything else we covered works the same way: headers, blobs, trees, commits, tags. Only the names got longer. For now most hosting services still use SHA one repositories, but the design was ready.

## s27 · Ep 01 · Recap
> The four objects, the header, the fan-out, the chain. Next: packfiles.
> Source: this episode.
So, under all of git is a simple, clever store. Content goes in, a hash comes out, and the hash is the name. Blobs hold bytes. Trees hold names. Commits hold snapshots and parents. Tags hold labels. Everything is compressed, immutable, and linked by hash. But we stored every object as its own compressed file. A real project has millions. Next time: packfiles, and how git squeezes years of history into a surprisingly small space.
