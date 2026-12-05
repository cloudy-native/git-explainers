# How Git Works · Special: How did we get here?

Bonus episode, 1920x1080, silent draft 1 (2026-11-27): captions only, no voice yet. Not a tutorial: a history, told era by era,
for people who lived through some of it. Split-flap year boards open each era. Reconstructed posts, dialogs and pages are
labelled on screen. Every date and figure carries its source under its scene heading.

## s01 · Special · How did we get here?
> Cold open: a wall of the file names and messages everyone has seen. Then the question.
> Source: illustrative, labelled.
Before you typed git commit, you probably did something like this. Report final dot doc. Report final two. Report final, really final. A folder called backup, a folder called backup old, and a colleague shouting across the room: who has the file open? Every programmer who has been around long enough has a scar from this. So how did we get from there to here?

## s02 · Special · Fifty years in one episode
> The road ahead on a timeline: 1972 to today.
> Source: the dates in this script.
This is the story of fifty years of trying to answer one question: what changed, who changed it, and how do we put it back? It is a story of locks and corrupted databases, of licence fights and late-night mailing list threads, and of one programmer who got so annoyed that he wrote his own tool in a couple of weeks. Let's start at the beginning.

## s03 · 1972 · Bell Labs
> Split-flap board: 1972 SCCS.
> Source: SCCS history; Rochkind, "The Source Code Control System", IEEE Transactions on Software Engineering, 1975.
Nineteen seventy two. Bell Labs.

## s04 · 1972 · SCCS: the first one
> A green-phosphor terminal; SCCS commands; one file at a time; the interleaved "weave".
> Source: Wikipedia "Source Code Control System" (prototype 1972, IBM 370, SNOBOL4); Rochkind 1975 paper.
Marc Rochkind builds the Source Code Control System, SCCS, first on an IBM System three seventy, written in SNOBOL four, and soon on Unix. It tracks one file at a time. Every version is woven into a single history file, so any old version can be pulled back out. To change a file you check it out for editing, and nobody else can. For the first time, the past is something a computer remembers for you.

## s05 · 1982 · Purdue
> Split-flap board: 1982 RCS.
> Source: RCS history; Tichy, "RCS: A System for Version Control", Software: Practice and Experience, July 1985.
Ten years later. Purdue University.

## s06 · 1982 · RCS: reverse deltas and locks
> Amber terminal: ci and co -l; a ",v" file; newest stored whole, older versions as reverse deltas.
> Source: Tichy 1985; RCS manual pages (ci, co).
Walter Tichy releases RCS, the Revision Control System. It stores the newest version whole and older ones as reverse deltas, because the newest is what you want most. Sound familiar? Git's packfiles make the same bet. Your history lives in a file with a comma v on the end. You check out with a lock, edit, check back in. Still one file at a time, and still, if your colleague holds the lock and has gone home, you wait.

## s07 · 1986 · Amsterdam
> Split-flap board: 1986 CVS.
> Source: Dick Grune, CVS history page (dickgrune.com); comp.sources.unix, 23 June 1986.
Nineteen eighty six. Amsterdam.

## s08 · 1986 · CVS: no more locks
> A Usenet post (reconstruction): comp.sources.unix, June 1986. Then copy-modify-merge: two people edit, CVS merges.
> Source: dickgrune.com CVS page (posted to comp.sources.unix on 23 June 1986); Berliner, "CVS II: Parallelizing Software Development", USENIX, January 1990.
Dick Grune posts a set of shell scripts to the Usenet group comp dot sources dot unix. They wrap RCS so a whole team can work at once, with a radical idea: no locks. Everyone edits their own copy, and the tool merges the changes when you update. In nineteen eighty nine Brian Berliner rewrites it in C, and the Concurrent Versions System, CVS, is on its way to running a generation of open source.

## s09 · 1990s · Living with CVS
> The CVS pain list: commits file by file, renames lose history, directories not versioned, branches feared.
> Source: CVS manual; Subversion book, "Subversion's history" (the CVS limitations it set out to fix).
If you used CVS, you remember the trade-offs. A commit was really a set of separate changes to separate files, so a network hiccup could leave half of it in. Renaming a file meant deleting it and adding a new one, and its history stayed behind. Directories were not versioned at all. And branching worked, technically, but merging a branch twice was an adventure most teams avoided.

## s10 · 1992 · Meanwhile, at work
> Split-flap board: 1992–1995, commercial tools.
> Source: Comparison of version-control software timelines (ClearCase 1992, Visual SourceSafe 1994, Perforce 1995).
Meanwhile, in the office.

## s11 · 1990s · The commercial era
> Three tool cards: ClearCase (1992), Visual SourceSafe (1994), Perforce (1995). A generic retro dialog: "file is checked out by another user" (illustrative).
> Source: same timeline; Perforce Software founded 1995 by Christopher Seiwald.
Companies bought their version control. ClearCase, from nineteen ninety two, with its views and config specs and a dedicated administrator if you were lucky. Visual SourceSafe, from nineteen ninety four, on countless Windows desktops, where the most familiar message was that someone else had the file checked out. Many teams learned to run its repair tool and hold their breath. And Perforce, from nineteen ninety five, fast and central, which became a favourite in games studios with giant binary files.

## s12 · 1999 · The web arrives
> Split-flap board: 1999 SourceForge.
> Source: SourceForge history (launched by VA Linux in 1999).
Nineteen ninety nine. The web.

## s13 · 1999 · Free hosting for everyone
> A web-1.0 project page (reconstruction): a download button and the anonymous CVS checkout line.
> Source: SourceForge history (VA Linux, 1999; free CVS hosting for open-source projects).
VA Linux launches SourceForge, and suddenly any open source project can get a home page, a bug tracker, mailing lists, download mirrors, and a CVS server, for free. If you were there, you remember copying that anonymous checkout command into your terminal, pressing enter at the empty password prompt, and watching files scroll by.

## s14 · 2000 · CollabNet
> Split-flap board: 2000 Subversion.
> Source: Subversion book, "Subversion's History".
Two thousand. Silicon Valley.

## s15 · 2000 · Subversion: CVS done right
> svn commands; atomic commits, versioned directories, global revision numbers. Milestones: self-hosting Aug 2001, 1.0 Feb 2004, merge tracking June 2008.
> Source: Subversion book, "Subversion's History" (design began May 2000, self-hosting 31 Aug 2001, 1.0 in Feb 2004); svn release history (1.0.0, 23 Feb 2004); IT Jungle and the svn book on 1.5 (merge tracking, June 2008).
CollabNet hires Karl Fogel and Ben Collins-Sussman to build a replacement for CVS. They call it Subversion, and for a while its slogan is, more or less, CVS done right. Commits are atomic: all or nothing. Directories and renames are versioned. Every commit gets one global revision number. It hosts itself from August two thousand one, reaches one point oh in February two thousand four, and wins over most of the open source world. Proper merge tracking, though, only arrives with one point five, in two thousand eight.

## s16 · 2000s · The distributed rebels
> A constellation: GNU arch, Darcs, Monotone, BitKeeper. Every clone is a full repository.
> Source: comparison timelines (GNU arch ~2001, Monotone April 2003, Darcs early 2000s); Monotone on GitHub (graydon/monotone).
Not everyone wanted a central server. A handful of rebels built distributed systems, where every copy is a complete repository with its whole history. GNU arch. Darcs, with its theory of patches. Monotone, by Graydon Hoare, who later created the Rust programming language, and whose ideas about naming everything by its hash would soon matter a lot. And one commercial tool, BitKeeper, which was about to make history.

## s17 · 2002 · The kernel
> Split-flap board: 2002 BitKeeper.
> Source: BitKeeper history (the Linux kernel adopts BitKeeper from February 2002, 2.5 series).
Two thousand two. The Linux kernel.

## s18 · 2002 · Linux on BitKeeper
> Patches by email, then BitKeeper: a free licence with strings attached.
> Source: Wikipedia "BitKeeper" (adopted Feb 2002; free licence barred work on competing tools); Linux Journal "A Git Origin Story".
For its first decade, Linux had no version control at all. Contributors emailed patches, and Linus Torvalds applied them by hand. By two thousand two that no longer scaled, and he moved the kernel to BitKeeper, made by Larry McVoy's company BitMover. It was fast, distributed, and free for open source projects, with conditions: among them, you could not work on a competing version control tool. Many kernel developers loved it. Others refused to touch it on principle.

## s19 · 2005 · The break
> A mailing-list message (reconstruction): "Kernel SCM saga..", 6 April 2005. The licence is withdrawn.
> Source: LKML archive, "Kernel SCM saga..", April 2005; BitKeeper history (Tridgell's SourcePuller, free licence withdrawn).
In early two thousand five, Andrew Tridgell, of Samba fame, wrote a tool that could talk to BitKeeper servers. BitMover saw it as reverse engineering. Tridgell said he had never used BitKeeper at all. Either way, BitMover withdrew the free licence. On the sixth of April, Linus posted to the kernel mailing list under the subject Kernel S C M saga. The kernel had lost its version control, and nothing else he tried was fast enough.

## s20 · 2005 · Two weeks in April
> Split-flap board: APRIL 2005.
> Source: Wikipedia "Git" and the git repository's first commit.
April two thousand five.

## s21 · 2005 · Git is born
> A day-by-day timeline: 3 April work starts, 7 April first commit (self-hosting), 18 April first merge, 19 April Mercurial announced; July, Junio Hamano; December, 1.0.
> Source: Wikipedia "Git" (development began 3 April, first commit 7 April, first multi-branch merge 18 April, maintenance to Junio Hamano July 2005, 1.0 on 21 December 2005); LKML "Mercurial v0.1" (Matt Mackall, 19 April 2005).
So Linus wrote his own. Work starts around the third of April. On the seventh he makes the very first commit, with the message: initial revision of git, the information manager from hell. Git is already tracking itself. On the eighteenth it performs its first merge of multiple branches. And one day later, Matt Mackall announces a rival with the same goals: Mercurial. In July, Linus hands git to Junio Hamano, who still maintains it today. Version one point oh ships in December.

## s22 · 2005 · Why it looked like that
> The design goals: speed, integrity by hash (Monotone's influence), distributed, the opposite of CVS. Content-addressed objects: the series callback.
> Source: Linus Torvalds, Google Tech Talk on git, May 2007; Git turns 20, GitHub Blog Q&A with Linus Torvalds (2025).
Linus had clear rules. It had to be fast enough to apply thousands of patches. It had to guarantee that what comes out is exactly what went in, so every object is named by its hash, an idea Monotone had already shown. It had to be distributed, like BitKeeper. And in his own words, when in doubt, do the opposite of what CVS did. Everything we covered in this series, blobs, trees, packs and refs, comes from those first few weeks.

## s23 · 2005 · The distributed wars
> Three rivals side by side: git, Mercurial, Bazaar. Who chose what.
> Source: Bazaar (Canonical, March 2005); PEP 374 (Python chooses Mercurial, 2009); PEP 385; Bitbucket launched Mercurial-only (The Register, 2019).
For a few years, the outcome was genuinely open. Git was fast but notoriously unfriendly. Mercurial was friendlier, and Python chose it. Bazaar, backed by Canonical, ran Ubuntu's Launchpad. Developers argued about it endlessly, in blog posts, on forums and at conferences. Each had real strengths, and each had loyal fans.

## s24 · 2008 · Social coding
> Split-flap board: 2008 GITHUB.
> Source: GitHub history (launched April 2008).
Two thousand eight.

## s25 · 2008 · Pull requests change everything
> A profile page sketch (reconstruction): fork, pull request, followers. Bitbucket the same year, for Mercurial.
> Source: GitHub launched April 2008 (Wikipedia "GitHub"); Bitbucket Mercurial-only at launch in 2008 (The Register, 21 Aug 2019).
A small startup launches GitHub, with the slogan social coding. It is not a new version control system. It is git, plus a web page for every project, a fork button, and the pull request. Contributing to a stranger's project becomes a few clicks. Bitbucket launches the same year, for Mercurial. But the gravity of GitHub pulls more and more projects, and their contributors, toward git.

## s26 · 2010s · Git everywhere
> Adoption bars: Stack Overflow survey 2015, 2018, 2022 (git vs Subversion). Milestones: Python to GitHub 2017, Windows to git 2017, Microsoft buys GitHub 2018, Bitbucket drops Mercurial 2020.
> Source: Stack Overflow developer survey figures via secondary summary (git 69.3% 2015, 87.2% 2018, 93.87% 2022; Subversion 36.9%, 16.1%, 5.18%); PEP 512 (CPython moved to GitHub 10 Feb 2017); Brian Harry, "The largest Git repo on the planet" (May 2017, about 3.5M files, 300 GB); Microsoft news (GitHub acquisition, $7.5B, June 2018); Atlassian, "Sunsetting Mercurial support in Bitbucket" (read-only July 2020). Check the survey figures against the survey pages before narration.
Then the dominoes fall. In Stack Overflow's developer survey, git goes from about sixty nine percent in two thousand fifteen to eighty seven percent in two thousand eighteen, and ninety four percent by two thousand twenty two, while Subversion falls from thirty seven to five. Python moves to GitHub in twenty seventeen. Microsoft moves Windows itself to git: three and a half million files, about three hundred gigabytes. A year later Microsoft buys GitHub for seven and a half billion dollars. And in twenty twenty, Bitbucket switches off Mercurial.

## s27 · Today · The twist
> BitKeeper open-sourced in 2016. Git turned 20 in 2025. New tools build on git's foundations.
> Source: BitKeeper (open-sourced under Apache 2.0, May 2016); Git turns 20, GitHub Blog (2025); Jujutsu and Sapling project pages (both work with git repositories).
And the twist. In twenty sixteen, BitKeeper, the tool whose licence started all this, was released as open source, under the Apache licence, eleven years too late to matter. Git turned twenty in twenty twenty five. And the story is not over: new tools like Jujutsu and Sapling rethink the experience on top, while still speaking git underneath.

## s28 · Today · How we got here
> The whole timeline at once, 1972 to today, then back to the cold open: report_final_v2 fades, git log appears.
> Source: this episode.
So that is how we got here. From Rochkind's one-file history in nineteen seventy two, through locks, merges, corrupted databases, free hosting, licence wars and two weeks in April, to a tool on almost every developer's machine. Next time you type git commit, spare a thought for everyone who shouted across the room asking who had the file open.
