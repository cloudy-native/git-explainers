#!/usr/bin/env python3
"""Writes episode.json and scenes/*.json for the special "How did we get here?".
Era openers are split-flap boards (the registry's split-flap-board block, one copy per scene); the rest are spec scenes."""
import json
import re
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parent.parent / "tools"))
import epkit  # noqa: E402

S = {}
RECON = "RECONSTRUCTION · NOT A SCREENSHOT"

# ---- era boards: (scene, board text, caption under the board)
BOARDS = {"s03": ("1972  SCCS", "Marc Rochkind · Bell Labs"), "s05": ("1982  RCS", "Walter Tichy · Purdue University"),
          "s07": ("1986  CVS", "Dick Grune · Amsterdam"), "s10": ("1992-1995", "ClearCase · SourceSafe · Perforce"),
          "s12": ("1999  THE WEB", "free hosting for open source"), "s14": ("2000  SVN", "CollabNet · Subversion"),
          "s17": ("2002  LINUX", "the kernel moves to BitKeeper"), "s20": ("APRIL 2005", "two weeks in April"),
          "s24": ("2008  GITHUB", "social coding")}
for sid, (_, sub) in BOARDS.items():
    S[sid] = [{"type": "text", "x": 160, "y": 700, "w": 1600, "align": "center", "size": 40, "font": "mono", "color": "paper", "text": sub, "at": 1.2}]

S["s01"] = [
    {"type": "files", "x": 160, "y": 170, "w": 820, "size": 30, "rows": [
        {"name": "report_final.doc", "kind": "file", "at": "Report final dot doc"},
        {"name": "report_final_2.doc", "kind": "file", "at": "Report final two"},
        {"name": "report_final_REALLY_final.doc", "kind": "file", "tone": "commit", "at": "Report final, really final", "hl": "Report final, really final"},
        {"name": "backup/", "kind": "dir", "at": "A folder called backup"},
        {"name": "backup_old/", "kind": "dir", "at": "a folder called backup old"},
        {"name": "backup_old_DONT_DELETE/", "kind": "dir", "at": "a folder called backup old", "delay": 0.4}]},
    {"type": "text", "x": 160, "y": 560, "w": 820, "size": 22, "font": "mono", "color": "muted", "text": "ILLUSTRATIVE", "at": "Report final dot doc"},
    {"type": "dialog", "x": 1040, "y": 220, "w": 720, "h": 280, "title": "File in use", "icon": "warn", "buttons": ["Retry", "Cancel"],
     "text": "report_final.doc is locked for editing by another user.", "at": "who has the file open", "shake": "who has the file open"},
    {"type": "statement", "x": 160, "y": 640, "w": 1600, "size": 64, "text": "So how did we get from *there* to here?", "at": "So how did we get"},
]

S["s02"] = [
    {"type": "statement", "y": 160, "size": 60, "text": "What changed? Who changed it? *Can we put it back?*", "at": "what changed, who changed it"},
    epkit.series_line("Let's start at the beginning", 1, "Let's start at the beginning") | {"nodes": [
        {"id": f"y{k}", "x": 200 + k * 190, "y": 470, "label": yr, "sub": nm, "tone": t, "at": "fifty years of trying", "delay": 0.18 * k,
         **({"parents": [f"y{k - 1}"]} if k else {})}
        for k, (yr, nm, t) in enumerate([("1972", "SCCS", "muted"), ("1982", "RCS", "muted"), ("1986", "CVS", "ref"), ("1994", "SourceSafe", "red"),
                                         ("2000", "Subversion", "ref"), ("2002", "BitKeeper", "tag"), ("2005", "git", "commit"), ("2008", "GitHub", "tree"),
                                         ("today", "?", "blob")])], "refs": [{"name": "you are here", "node": "y0", "tone": "commit", "at": "Let's start at the beginning"}]},
    {"type": "strip", "x": 160, "y": 680, "w": 290, "h": 76, "gap": 26, "size": 26, "tokens": ["locks", "corruption", "licence fights", "mailing lists", "two weeks"],
     "tones": ["red", "red", "tag", "ref", "commit"], "at": "It is a story of locks", "stagger": 0.5},
]

S["s04"] = [
    {"type": "term", "x": 160, "y": 170, "w": 960, "size": 28, "skin": "crt", "prompt": "% ", "title": "PWB/UNIX · SCCS", "at": "Marc Rochkind builds",
     "lines": [{"cmd": "admin -iprog.c s.prog.c", "at": "It tracks one file"}, {"cmd": "get -e s.prog.c", "at": "To change a file you check"},
               {"print": "1.1\nnew delta 1.2\n42 lines", "at": "To change a file you check", "delay": 0.6},
               {"cmd": "delta s.prog.c", "at": "and nobody else can"}, {"print": "comments? fix overflow in parser", "at": "and nobody else can", "delay": 0.6}]},
    {"type": "text", "x": 160, "y": 560, "w": 960, "size": 22, "font": "mono", "color": "muted", "text": RECON + " · SCCS COMMAND STYLE", "at": "It tracks one file"},
    {"type": "cards", "x": 1180, "w": 580, "y": 170, "h": 150, "cols": 1, "gap": 22, "title_size": 30, "sub_size": 24, "items": [
        {"title": "IBM 370 · SNOBOL4", "lines": ["the first prototype, 1972"], "tone": "muted", "at": "first on an IBM System"},
        {"title": "one file at a time", "lines": ["s.prog.c holds every version"], "tone": "ref", "at": "It tracks one file at a time"},
        {"title": "the weave", "lines": ["all versions interleaved"], "tone": "tree", "at": "Every version is woven"}]},
    {"type": "statement", "x": 160, "y": 660, "w": 1600, "align": "left", "size": 48, "text": "The past, *remembered by a computer*.", "at": "For the first time, the past"},
]

S["s06"] = [
    {"type": "term", "x": 160, "y": 170, "w": 900, "size": 28, "skin": "amber", "prompt": "% ", "title": "4.2BSD · RCS", "at": "Walter Tichy releases RCS",
     "lines": [{"cmd": "co -l prog.c", "at": "You check out with a lock"}, {"print": "prog.c,v  -->  prog.c\nrevision 1.4 (locked)", "at": "You check out with a lock", "delay": 0.5},
               {"cmd": "ci prog.c", "at": "check back in"}, {"print": "prog.c,v  <--  prog.c\nnew revision: 1.5; previous revision: 1.4", "at": "check back in", "delay": 0.5}]},
    {"type": "text", "x": 160, "y": 530, "w": 900, "size": 22, "font": "mono", "color": "muted", "text": RECON + " · RCS OUTPUT STYLE", "at": "Walter Tichy releases RCS"},
    {"type": "dag", "r": 26, "nodes": [
        {"id": "a", "x": 1180, "y": 260, "label": "1.1", "sub": "Δ", "tone": "tree", "at": "older ones as reverse deltas"},
        {"id": "b", "x": 1380, "y": 260, "label": "1.2", "sub": "Δ", "tone": "tree", "parents": ["c"], "at": "older ones as reverse deltas", "delay": 0.2},
        {"id": "c", "x": 1580, "y": 260, "label": "1.3", "sub": "whole", "tone": "blob", "at": "It stores the newest version whole"}]},
    {"type": "chip", "x": 1120, "y": 400, "w": 640, "h": 76, "size": 26, "text": "same bet as git's packfiles (ep 02)", "tone": "tree", "at": "Sound familiar"},
    {"type": "files", "x": 1120, "y": 520, "w": 640, "size": 30, "rows": [{"name": "prog.c,v", "kind": "blob", "note": "comma v", "tone": "blob", "at": "a comma v on the end"}]},
    {"type": "dialog", "x": 160, "y": 600, "w": 900, "h": 220, "title": "co: prog.c,v", "icon": "stop", "buttons": ["Wait"],
     "text": "revision 1.5 is already locked by *bob*. bob has gone home.", "at": "if your colleague holds the lock", "shake": "you wait"},
]

S["s08"] = [
    {"type": "post", "x": 160, "y": 160, "w": 980, "size": 23, "skin": "paper", "rot": -1.2, "at": "Dick Grune posts", "label": RECON + " · DATE AND GROUP FROM GRUNE'S CVS PAGE",
     "headers": [("Newsgroups", "comp.sources.unix"), ("From", "Dick Grune"), ("Date", "23 Jun 1986"), ("Subject", "cvs: concurrent versions on top of RCS")],
     "body": "A set of shell scripts around RCS.\nSeveral people can work on the same files\nat the same time. No locks: the scripts\nmerge your changes when you update."},
    {"type": "dag", "r": 26, "nodes": [
        {"id": "base", "x": 1300, "y": 220, "label": "1.4", "sub": "shared", "tone": "muted", "at": "Everyone edits their own copy"},
        {"id": "al", "x": 1220, "y": 420, "label": "alice", "tone": "ref", "parents": ["base"], "at": "Everyone edits their own copy", "delay": 0.2},
        {"id": "bo", "x": 1560, "y": 420, "label": "bob", "tone": "tag", "parents": ["base"], "at": "Everyone edits their own copy", "delay": 0.4},
        {"id": "m", "x": 1400, "y": 600, "label": "1.5", "sub": "merged on update", "tone": "tree", "parents": ["al", "bo"], "at": "the tool merges the changes"}]},
    {"type": "statement", "x": 1180, "y": 100, "w": 580, "size": 64, "text": "No *locks*.", "at": "with a radical idea"},
    {"type": "chip", "x": 160, "y": 700, "w": 980, "h": 84, "size": 28, "text": "1989: Brian Berliner rewrites it in C → CVS", "tone": "ref", "at": "In nineteen eighty nine"},
]

S["s09"] = [
    {"type": "term", "x": 160, "y": 170, "w": 1000, "size": 25, "title": "~/project", "at": "A commit was really",
     "lines": [{"cmd": "cvs commit -m 'fix login'", "at": "A commit was really"},
               {"print": "cvs commit: Up-to-date check failed for `auth.c'\ncvs [commit aborted]: correct above errors first!", "tone": "red", "at": "so a network hiccup"},
               {"cmd": "cvs remove old.c && cvs add new.c", "at": "Renaming a file meant"}]},
    {"type": "text", "x": 160, "y": 430, "w": 1000, "size": 22, "font": "mono", "color": "muted", "text": RECON + " · CVS MESSAGES AS USERS REMEMBER THEM", "at": "A commit was really"},
    {"type": "list", "x": 1220, "y": 190, "w": 560, "size": 30, "tone": "red", "items": [
        {"text": "commits are per file", "mark": "✗", "at": "A commit was really"},
        {"text": "renames lose history", "mark": "✗", "at": "Renaming a file meant"},
        {"text": "directories unversioned", "mark": "✗", "at": "Directories were not versioned"},
        {"text": "merging twice: brave", "mark": "✗", "at": "merging a branch twice"}]},
    {"type": "statement", "x": 160, "y": 600, "w": 1600, "size": 56, "text": "It *worked*. Mostly.", "at": "And branching worked"},
]

S["s11"] = [
    {"type": "cards", "y": 170, "h": 200, "cols": 3, "title_size": 34, "sub_size": 24, "items": [
        {"title": "ClearCase · 1992", "lines": ["views and config specs", "an admin, if you were lucky"], "tone": "tag", "at": "ClearCase, from nineteen"},
        {"title": "SourceSafe · 1994", "lines": ["on countless Windows desktops", "exclusive checkouts"], "tone": "red", "at": "Visual SourceSafe"},
        {"title": "Perforce · 1995", "lines": ["fast and central", "games studios, huge binaries"], "tone": "ref", "at": "And Perforce"}]},
    {"type": "dialog", "x": 500, "y": 440, "w": 920, "h": 260, "title": "Check Out", "icon": "warn", "buttons": ["OK"],
     "text": "The file *Main.frm* is checked out by another user.", "at": "someone else had the file checked out", "shake": "someone else had the file checked out"},
    {"type": "text", "x": 500, "y": 712, "w": 920, "size": 22, "font": "mono", "color": "muted", "text": "ILLUSTRATIVE DIALOG", "at": "someone else had the file checked out"},
    {"type": "chip", "x": 160, "y": 760, "w": 760, "h": 70, "size": 26, "text": "run the repair tool… hold your breath", "tone": "red", "at": "Many teams learned"},
]

S["s13"] = [
    {"type": "box", "x": 160, "y": 160, "w": 1000, "h": 400, "title": "hello-world · open source project", "tone": "ref", "at": "VA Linux launches SourceForge",
     "sub": "Summary · Home page · Bugs · Mailing lists · Files · CVS\n\n▼ Download hello-world-0.3.tar.gz (42 KB)\n\nAnonymous CVS access:\ncvs -d:pserver:anonymous@cvs.example.net:/cvsroot/hello login"},
    {"type": "text", "x": 160, "y": 575, "w": 1000, "size": 22, "font": "mono", "color": "muted", "text": RECON + " · A 2000-ERA PROJECT PAGE", "at": "VA Linux launches SourceForge"},
    {"type": "list", "x": 1220, "y": 180, "w": 540, "size": 30, "tone": "tree", "items": [
        {"text": "a home page", "mark": "✓", "at": "a home page, a bug tracker"}, {"text": "a bug tracker", "mark": "✓", "at": "a bug tracker, mailing lists"},
        {"text": "mailing lists", "mark": "✓", "at": "mailing lists, download mirrors"}, {"text": "download mirrors", "mark": "✓", "at": "download mirrors, and a CVS"},
        {"text": "a CVS server · free", "mark": "✓", "at": "and a CVS server, for free"}]},
    {"type": "term", "x": 160, "y": 640, "w": 1600, "size": 25, "title": "1999", "at": "copying that anonymous checkout",
     "lines": [{"cmd": "cvs -d:pserver:anonymous@cvs.example.net:/cvsroot/hello login", "at": "copying that anonymous checkout"},
               {"print": "CVS password: ", "at": "at the empty password prompt"}, {"print": "U hello/main.c\nU hello/Makefile", "at": "watching files scroll by"}]},
]

S["s15"] = [
    {"type": "statement", "y": 150, "size": 64, "text": "\"CVS done *right*\"", "at": "CVS done right"},
    {"type": "term", "x": 160, "y": 290, "w": 860, "size": 27, "title": "~/project", "at": "Commits are atomic",
     "lines": [{"cmd": "svn commit -m 'rename parser'", "at": "Commits are atomic"}, {"print": "Committed revision 4512.", "tone": "tree", "at": "Every commit gets one global"}]},
    {"type": "text", "x": 160, "y": 470, "w": 860, "size": 22, "font": "mono", "color": "muted", "text": "ILLUSTRATIVE REVISION NUMBER", "at": "Commits are atomic"},
    {"type": "list", "x": 1080, "y": 300, "w": 700, "size": 30, "tone": "tree", "items": [
        {"text": "atomic: all or nothing", "mark": "✓", "at": "Commits are atomic"},
        {"text": "directories + renames", "mark": "✓", "at": "Directories and renames"},
        {"text": "one global revision number", "mark": "✓", "at": "Every commit gets one global"}]},
    {"type": "dag", "r": 22, "nodes": [
        {"id": "a", "x": 300, "y": 640, "label": "May 2000", "sub": "design begins", "tone": "ref", "at": "It hosts itself"},
        {"id": "b", "x": 700, "y": 640, "label": "31 Aug 2001", "sub": "self-hosting", "tone": "ref", "parents": ["a"], "at": "It hosts itself"},
        {"id": "c", "x": 1100, "y": 640, "label": "23 Feb 2004", "sub": "1.0", "tone": "tree", "parents": ["b"], "at": "reaches one point oh"},
        {"id": "d", "x": 1500, "y": 640, "label": "June 2008", "sub": "1.5: merge tracking", "tone": "blob", "parents": ["c"], "at": "Proper merge tracking"}]},
]

S["s16"] = [
    {"type": "statement", "y": 150, "size": 56, "text": "Every copy is a *complete* repository.", "at": "where every copy is a complete"},
    {"type": "dag", "r": 34, "nodes": [
        {"id": "ar", "x": 380, "y": 420, "label": "GNU arch", "sub": "~2001", "tone": "muted", "at": "GNU arch"},
        {"id": "da", "x": 760, "y": 560, "label": "Darcs", "sub": "a theory of patches", "tone": "tag", "at": "Darcs, with its theory"},
        {"id": "mo", "x": 1160, "y": 400, "label": "Monotone", "sub": "Graydon Hoare · 2003", "tone": "tree", "at": "Monotone, by Graydon Hoare"},
        {"id": "bk", "x": 1540, "y": 560, "label": "BitKeeper", "sub": "commercial", "tone": "commit", "at": "And one commercial tool"}]},
    {"type": "chip", "x": 860, "y": 730, "w": 900, "h": 70, "size": 26, "text": "later: created Rust · named everything by hash", "tone": "tree", "at": "who later created the Rust"},
]

S["s18"] = [
    {"type": "flow", "x": 160, "y": 190, "w": 1600, "h": 140, "title_size": 30, "sub_size": 22, "items": [
        {"title": "contributors", "sub": "email patches", "tone": "ref", "at": "Contributors emailed patches"},
        {"title": "Linus", "sub": "applies them by hand", "tone": "commit", "at": "applied them by hand"},
        {"title": "a release", "sub": "tarball + patch", "tone": "blob", "at": "applied them by hand", "delay": 0.4}]},
    {"type": "statement", "y": 400, "size": 52, "text": "Then it *stopped scaling*.", "at": "By two thousand two"},
    {"type": "split", "y": 520, "h": 260, "at": "he moved the kernel to BitKeeper",
     "left": {"title": "BitKeeper", "lines": ["fast, distributed", "free for open source"], "tone": "tree", "at": "It was fast, distributed"},
     "right": {"title": "…with conditions", "lines": ["no work on a competing", "version control tool"], "tone": "red", "at": "with conditions"}},
]

S["s19"] = [
    {"type": "chip", "x": 160, "y": 170, "w": 760, "h": 80, "size": 28, "text": "Andrew Tridgell · a tool that talks to BitKeeper", "tone": "ref", "at": "Andrew Tridgell, of Samba"},
    {"type": "split", "y": 290, "h": 200, "at": "BitMover saw it",
     "left": {"title": "BitMover", "lines": ["reverse engineering"], "tone": "commit", "at": "BitMover saw it"},
     "right": {"title": "Tridgell", "lines": ["never used BitKeeper at all"], "tone": "ref", "at": "Tridgell said he had never"}},
    {"type": "statement", "x": 160, "y": 530, "w": 700, "align": "left", "size": 110, "text": "REVOKED.", "color": "red", "at": "BitMover withdrew the free"},
    {"type": "camera", "at": "BitMover withdrew the free", "zoom": 0.08, "slideX": 80, "reset": "On the sixth of April"},
    {"type": "post", "x": 900, "y": 520, "w": 860, "size": 22, "skin": "mail", "rot": 1.2, "at": "On the sixth of April", "label": "RECONSTRUCTION · SUBJECT + DATE: LKML",
     "headers": [("From", "Linus Torvalds"), ("To", "Linux Kernel Mailing List"), ("Date", "Wed, 6 Apr 2005"), ("Subject", "Kernel SCM saga..")],
     "body": "(paraphrased) No more BitKeeper for the kernel.\nLooking at the alternatives…"},
]

S["s21"] = [
    {"type": "dag", "r": 26, "nodes": [
        {"id": "a", "x": 230, "y": 330, "label": "3 Apr", "sub": "work starts", "tone": "muted", "at": "Work starts around"},
        {"id": "b", "x": 520, "y": 330, "label": "7 Apr", "sub": "first commit", "tone": "commit", "parents": ["a"], "at": "On the seventh"},
        {"id": "c", "x": 810, "y": 330, "label": "18 Apr", "sub": "first merge", "tone": "commit", "parents": ["b"], "at": "On the eighteenth"},
        {"id": "d", "x": 1100, "y": 330, "label": "19 Apr", "sub": "Mercurial!", "tone": "tag", "parents": ["c"], "at": "Matt Mackall announces"},
        {"id": "e", "x": 1390, "y": 330, "label": "Jul", "sub": "Junio Hamano", "tone": "ref", "parents": ["d"], "at": "Linus hands git to Junio"},
        {"id": "f", "x": 1680, "y": 330, "label": "21 Dec", "sub": "git 1.0", "tone": "tree", "parents": ["e"], "at": "Version one point oh"}]},
    {"type": "term", "x": 160, "y": 520, "w": 1600, "size": 26, "title": "git.git", "at": "he makes the very first commit",
     "lines": [{"cmd": "git log --reverse --format='%h %ad %s' --date=short | head -1", "at": "he makes the very first commit"},
               {"print": "e83c516 2005-04-07 Initial revision of \"git\", the information manager from hell", "tone": "commit", "at": "initial revision of git"}]},
    {"type": "marker", "x": 330, "y": 630, "w": 1040, "h": 56, "style": "underline", "tone": "commit", "at": "the information manager from hell"},
    {"type": "camera", "at": "initial revision of git", "zoom": 0.1, "slideY": -110, "origin": "50% 70%", "reset": "On the eighteenth"},
    {"type": "chip", "x": 160, "y": 760, "w": 760, "h": 70, "size": 26, "text": "git is already tracking itself", "tone": "tree", "at": "Git is already tracking itself"},
]

S["s22"] = [
    {"type": "cards", "y": 170, "h": 170, "cols": 2, "title_size": 32, "sub_size": 24, "items": [
        {"title": "fast", "lines": ["apply thousands of patches"], "tone": "blob", "at": "It had to be fast"},
        {"title": "integrity", "lines": ["named by hash, like Monotone"], "tone": "tree", "at": "It had to guarantee"},
        {"title": "distributed", "lines": ["like BitKeeper"], "tone": "ref", "at": "It had to be distributed"},
        {"title": "not CVS", "lines": ["if in doubt: the exact opposite"], "tone": "red", "at": "when in doubt, do the opposite"}]},
    {"type": "strip", "x": 160, "y": 600, "w": 290, "h": 80, "gap": 26, "size": 28, "tokens": ["blobs", "trees", "commits", "packs", "refs"],
     "tones": ["blob", "tree", "commit", "ref", "ref"], "label": "EVERYTHING IN THIS SERIES", "at": "Everything we covered", "stagger": 0.3},
    {"type": "text", "x": 160, "y": 720, "w": 1600, "size": 26, "color": "muted", "text": "design rules as Linus described them · 2007 Google talk; Wikipedia \"Git\"",
     "at": "Linus had clear rules"},
]

S["s23"] = [
    {"type": "cards", "y": 180, "h": 300, "cols": 3, "title_size": 40, "sub_size": 26, "items": [
        {"title": "git", "lines": ["fast", "notoriously unfriendly", "the kernel"], "tone": "commit", "at": "Git was fast"},
        {"title": "Mercurial", "lines": ["friendlier", "Python chose it (2009)", "Mozilla"], "tone": "tag", "at": "Mercurial was friendlier"},
        {"title": "Bazaar", "lines": ["backed by Canonical", "Ubuntu's Launchpad"], "tone": "blob", "at": "Bazaar, backed by Canonical"}]},
    {"type": "statement", "y": 600, "size": 52, "text": "Blog posts. Flame wars. *Conference talks*.", "at": "Developers argued about it"},
]

S["s25"] = [
    {"type": "box", "x": 160, "y": 170, "w": 1000, "h": 320, "title": "octocat / hello-world", "tone": "tree", "at": "It is git, plus a web page",
     "sub": "★ Star   ⑂ Fork   ⇄ Pull requests   Issues\n\nREADME.md\nA tiny project. Contributions welcome!"},
    {"type": "text", "x": 160, "y": 505, "w": 1000, "size": 22, "font": "mono", "color": "muted", "text": RECON + " · A 2008-ERA PROJECT PAGE", "at": "It is git, plus a web page"},
    {"type": "flow", "x": 160, "y": 580, "w": 1600, "h": 120, "title_size": 30, "sub_size": 22, "items": [
        {"title": "fork", "sub": "your own copy", "tone": "ref", "at": "a fork button"},
        {"title": "change", "sub": "push a branch", "tone": "blob", "at": "and the pull request"},
        {"title": "pull request", "sub": "a few clicks", "tone": "tree", "at": "Contributing to a stranger's"}]},
    {"type": "chip", "x": 1220, "y": 200, "w": 540, "h": 80, "size": 28, "text": "\"social coding\"", "tone": "tree", "at": "with the slogan social coding"},
    {"type": "chip", "x": 1220, "y": 320, "w": 540, "h": 80, "size": 26, "text": "Bitbucket · 2008 · Mercurial", "tone": "tag", "at": "Bitbucket launches the same"},
]

S["s26"] = [
    {"type": "bars", "x": 160, "y": 170, "w": 1000, "max": 100, "label_w": 260, "rh": 40, "gap": 14, "size": 22, "rows": [
        {"label": "git 2015", "value": 69.3, "tone": "commit", "at": "git goes from about sixty"},
        {"label": "git 2018", "value": 87.2, "tone": "commit", "at": "eighty seven percent"},
        {"label": "git 2022", "value": 93.9, "tone": "commit", "at": "ninety four percent"},
        {"label": "svn 2015", "value": 36.9, "tone": "ref", "at": "while Subversion falls"},
        {"label": "svn 2018", "value": 16.1, "tone": "ref", "at": "while Subversion falls", "delay": 0.3},
        {"label": "svn 2022", "value": 5.2, "tone": "ref", "at": "from thirty seven to five"}]},
    {"type": "text", "x": 160, "y": 520, "w": 1000, "size": 20, "font": "mono", "color": "muted", "text": "STACK OVERFLOW DEVELOPER SURVEY · % OF RESPONDENTS", "at": "In Stack Overflow's developer"},
    {"type": "list", "x": 1200, "y": 180, "w": 560, "size": 26, "tone": "tree", "items": [
        {"text": "2017 · Python → GitHub", "at": "Python moves to GitHub"},
        {"text": "2017 · Windows → git", "at": "Microsoft moves Windows itself"},
        {"text": "2018 · Microsoft buys GitHub", "at": "A year later Microsoft buys"},
        {"text": "2020 · Bitbucket drops hg", "at": "Bitbucket switches off Mercurial"}]},
    {"type": "stat", "x": 160, "y": 600, "w": 760, "align": "left", "value": 3.5, "decimals": 1, "suffix": "M files", "size": 100, "tone": "ref",
     "label": "WINDOWS IN GIT · ~300 GB", "at": "three and a half million files"},
    {"type": "stat", "x": 1000, "y": 600, "w": 760, "align": "left", "value": 7.5, "decimals": 1, "prefix": "$", "suffix": "B", "size": 100, "tone": "tree",
     "label": "MICROSOFT BUYS GITHUB · 2018", "at": "for seven and a half billion"},
    {"type": "camera", "at": "for seven and a half billion", "zoom": 0.06, "slideY": -40},
]

S["s27"] = [
    {"type": "statement", "y": 170, "size": 80, "text": "And *the twist*.", "at": "And the twist", "out": "In twenty sixteen"},
    {"type": "split", "y": 200, "h": 260, "at": "In twenty sixteen",
     "left": {"title": "2005", "lines": ["free BitKeeper licence", "withdrawn"], "tone": "red", "at": "In twenty sixteen"},
     "right": {"title": "2016", "lines": ["BitKeeper goes open source", "(Apache licence)"], "tone": "tree", "at": "was released as open source"}},
    {"type": "chip", "x": 160, "y": 520, "w": 760, "h": 80, "size": 30, "text": "git turns 20 · 2025", "tone": "commit", "at": "Git turned twenty"},
    {"type": "strip", "x": 1000, "y": 520, "w": 360, "h": 80, "gap": 40, "size": 30, "tokens": ["Jujutsu", "Sapling"], "tones": ["tag", "ref"],
     "at": "new tools like Jujutsu"},
    {"type": "text", "x": 1000, "y": 620, "w": 760, "size": 26, "color": "muted", "text": "…still speaking git underneath", "at": "still speaking git underneath"},
]

S["s28"] = [
    {"type": "dag", "r": 24, "nodes": [
        {"id": f"z{k}", "x": 200 + k * 190, "y": 330, "label": yr, "sub": nm, "tone": t, "at": "So that is how we got here", "delay": 0.15 * k,
         **({"parents": [f"z{k - 1}"]} if k else {})}
        for k, (yr, nm, t) in enumerate([("1972", "SCCS", "muted"), ("1982", "RCS", "muted"), ("1986", "CVS", "ref"), ("1994", "SourceSafe", "red"),
                                         ("1999", "free hosting", "ref"), ("2000", "Subversion", "ref"), ("2005", "git", "commit"), ("2008", "GitHub", "tree"),
                                         ("today", "you", "blob")])],
     "refs": [{"name": "HEAD", "node": "z8", "tone": "commit", "at": "to a tool on almost every"}]},
    {"type": "term", "x": 360, "y": 520, "w": 1200, "size": 30, "title": "~/report", "at": "Next time you type git commit",
     "lines": [{"cmd": "git commit -m \"report: final\"", "at": "Next time you type git commit"},
               {"print": "[main 1a2b3c4] report: final", "tone": "tree", "at": "spare a thought"}]},
    {"type": "text", "x": 360, "y": 690, "w": 1200, "size": 22, "font": "mono", "color": "muted", "text": "ILLUSTRATIVE OUTPUT", "at": "Next time you type git commit"},
]

# ---- episode.json: era boards are bare (no header) and hold long enough for the flaps to settle
script = (EP / "SCRIPT.md").read_text()
ids = re.findall(r"^## (\S+) · (?:[^·\n]+ · )?(.+)$", script, re.M)
scenes = []
for sid, title in ids:
    sc = {"id": sid, "yt_chapter": title}
    if sid in BOARDS:
        sc.update({"bare": True, "min_dur": 5.5, "blocks": [epkit.flap(EP, sid, BOARDS[sid][0])]})
        del sc["yt_chapter"]
    scenes.append(sc)
scenes[0]["yt_chapter"] = "Before version control"
(EP / "episode.json").write_text(json.dumps({
    "title": "How Git Works · Special: How did we get here?", "format": "landscape", "draft": True, "wps": 2.6, "lead": 0.4, "tail": 1.2,
    "mark": "How Git Works · Special", "notes": "DRAFT 1 (2026-11-27): captions only, timing estimated. Era boards: split-flap-board registry block.",
    "scenes": scenes}, indent=1))
epkit.write(EP, S)
