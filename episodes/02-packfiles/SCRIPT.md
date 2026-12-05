# How Git Works 02: Packfiles

Long-form explainer, 1920x1080, silent draft 1 (2026-11-26): captions only, no voice yet.
Every number, hash and output comes from demo/ep02.py (git 2.56.1): one 3,000-row inventory.csv committed 40 times,
3 rows changed per commit, then git gc. Outside facts carry their source under the scene heading.

## s01 · Ep 02 · How Git Works
> Title card and the series line; "you are here" moves from 01 to 02.
> Source: series plan.
Welcome back to How Git Works. Last time we saw that git stores every version of every file as a whole, compressed object, named by its hash. That raises an obvious question. If every version is stored whole, why isn't every repository enormous? This is episode two: packfiles, and how git squeezes years of history into a surprisingly small space.

## s02 · Ep 02 · Forty versions of one file
> The demo: a 3,000-row CSV, 40 commits, three rows changed each time. A file tree of loose objects grows.
> Source: demo csv_lines, csv_kib, commits, diff_stat_last.
Here is our experiment. One file, inventory dot c s v, three thousand rows, about seventy eight kilobytes. We commit it forty times, and each commit changes just three rows. Ask git what changed between two versions and it says one file, three insertions, three deletions. A tiny change. But as we learned last time, each version is a brand new blob, stored whole.

## s03 · Ep 02 · The loose-object bill
> count-objects before gc: 121 loose objects, 1.88 MiB. One blob: 78 KiB raw, 36 KiB on disk.
> Source: demo count_before, blob_raw_kib, blob_loose_kib, zlib_ratio, raw_total_kib.
Let's look at the bill. Git count-objects reports one hundred twenty one loose objects, using about one point eight eight megabytes. Each version of the file is zlib compressed, which helps a little: seventy eight kilobytes shrinks to thirty six, a bit over two times smaller. But forty nearly identical copies are still forty copies. The raw content adds up to over three megabytes, for a file that only ever changed three rows at a time.

## s04 · Ep 02 · Enter git gc
> depth-scatter-assemble: 121 loose object chips float, then fly into one pack. count-objects after.
> Source: demo count_after, in_pack, size_pack_kib.
Now run git gc, short for garbage collect, though most of its work is tidying, not throwing away. All one hundred twenty one loose objects are gathered up and written into a single file called a packfile. Count again: zero loose objects, one hundred twenty one in one pack, and the pack is seventy six kilobytes. From almost two megabytes down to seventy six kilobytes, with nothing lost.

## s05 · Ep 02 · The numbers
> Bars: raw content, loose objects, packfile. The ratio counts up.
> Source: demo raw_total_kib, loose_kib, pack_kib, savings_x.
Put the three numbers side by side. The raw content of every version: over three thousand kilobytes. Stored as loose, compressed objects: about nineteen hundred. Stored in a packfile: seventy two kilobytes for the pack itself. That is about forty four times smaller than the raw content. Compression alone cannot do that. Something smarter is going on.

## s06 · Ep 02 · Inside the pack folder
> The pack directory: .pack, .idx, .rev, all named by one checksum.
> Source: demo pack_files.
Look in dot git, objects, pack. There are three files with the same long name. The dot pack file holds the objects themselves. The dot idx file is an index, so git can find one object without reading the whole pack. And the dot rev file is a reverse index, which we will meet later. The name is a checksum of the pack's contents, so, just like objects, a pack is named by what is inside it.

## s07 · Ep 02 · The pack header
> Hexdump of the first 12 bytes: PACK, version 2, object count 121. Then objects, then a 20-byte checksum.
> Source: demo pack_head_hex, pack_count. Pack format: git's gitformat-pack documentation.
The pack file's format is refreshingly simple. The first four bytes spell P A C K. The next four give the version, two. The next four give the number of objects, here one hundred twenty one. Then come the objects, one after another, each with a small header saying its type and size. And at the very end, a twenty byte checksum of everything before it, so a damaged pack is caught immediately.

## s08 · Ep 02 · Deltas
> A base version as a bar; the next version rebuilt from "copy" runs and one small "insert".
> Source: illustration of git's delta format (copy and insert instructions), gitformat-pack.
Here is the trick. Inside a pack, an object does not have to be stored whole. It can be stored as a delta: a short recipe that rebuilds it from another object, called its base. The recipe has only two kinds of instruction. Copy, which says take this many bytes from this position in the base. And insert, which says here are some brand new bytes. Our versions are almost identical, so the recipe is mostly copies, plus a few inserted rows.

## s09 · Ep 02 · Forty-four bytes
> batch-check rows: the newest blob stored whole (80,060 bytes, 31,140 on disk); older ones 44 bytes on disk, with a delta base.
> Source: demo batch_check (git cat-file --batch-check with objectsize:disk and deltabase).
Let's check real objects. Ask git for the size of each version, and its size on disk. Every version is eighty thousand and sixty bytes when unpacked. The newest one takes about thirty one thousand bytes on disk: stored whole, just compressed. The version before it takes forty four bytes. Forty four. It is a delta, and git even tells us its base: the newest version.

## s10 · Ep 02 · Backwards on purpose
> Timeline of versions: the newest whole, older ones pointing forward to newer bases.
> Source: demo batch_check; pack heuristics in git's Documentation/technical/pack-heuristics.
Notice the direction. You might expect the oldest version to be whole and each newer one to be a delta on top. Git usually does the opposite. The newest version is stored whole, and older versions are deltas that point toward newer ones. Why? Because you read recent versions far more often than ancient ones, so the version you need most is the one that is fastest to get.

## s11 · Ep 02 · Delta chains
> A chain: a delta whose base is a delta whose base is whole. The chain-length histogram from verify-pack.
> Source: demo vp_chains, vp_deltas, pack_depth.
A delta's base can itself be a delta, forming a chain. To read the far end, git starts from the whole object and applies each recipe in turn. Our pack has thirty eight deltas, in chains up to nineteen long. Long chains save space but cost time to read, so git caps the depth. The default limit is fifty.

## s12 · Ep 02 · Choosing a base
> Objects sorted by type, name and size; a window of ten slides along, trying each neighbour as a base.
> Source: pack.window default 10, pack.depth default 50 (git-config pack.window, pack.depth); sorting per pack-heuristics.
How does git choose which object to delta against? Trying every pair would take forever. Instead git sorts the objects so that likely matches sit next to each other: by type, then by file name, then by size. Then it slides a window along the list. For each object it tries the ten objects before it as possible bases, and keeps whichever gives the smallest delta. Simple, fast, and remarkably effective.

## s13 · Ep 02 · The index file
> The .idx header (ff 74 4f 63, version 2), then 256 fan-out entries. The last one is 121.
> Source: demo idx_head_hex, idx_fan_ff. Index format: gitformat-pack.
Now, finding one object inside a pack. That is the job of the dot idx file. It starts with a magic number and a version, then a fan-out table: two hundred fifty six counters, one for each possible first byte of a hash. Entry number n says how many objects have a first byte up to n. So the last entry is simply the total, one hundred twenty one. Then comes the sorted list of every object name, and where each object starts in the pack.

## s14 · Ep 02 · Binary search
> 121 sorted names as ticks; a window halves at each step until it lands on the target blob.
> Source: demo pack_ids_sorted, blob_last.
Because the names are sorted, git can use binary search. Look at the middle name. If the one you want is smaller, throw away the top half. If it is bigger, throw away the bottom half. Repeat. Each step halves what is left, so one hundred twenty one names take at most seven steps. And the fan-out table gives a head start, jumping straight to the names that share the first byte.

## s15 · Ep 02 · At scale
> Steps grow with the logarithm: 121 -> 7, a million -> 20, a hundred million -> 27.
> Source: arithmetic, log2.
This scales beautifully. A million objects need about twenty steps. A hundred million, about twenty seven. That is why git can answer show me this object instantly, even in a repository with decades of history, without loading the whole pack into memory.

## s16 · Ep 02 · The reverse index
> The .rev file maps pack order back to index order.
> Source: demo pack_files; git RelNotes 2.41.0 ("on-disk reverse index … enabled by default").
The third file, dot rev, answers the opposite question. The index is sorted by name, but objects sit in the pack in a different order. The reverse index maps a position in the pack back to its entry in the index. That lets git work out each object's size on disk, the next object's start minus this one's, quickly and without scanning.

## s17 · Ep 02 · The commit graph
> gc also writes objects/info/commit-graph (CGPH header): parents and generation numbers, ready to read.
> Source: demo commit_graph, commit_graph_head; gc.writeCommitGraph default true.
Git gc writes one more file, called the commit graph. Walking history normally means inflating commit after commit just to read their parent lines. The commit graph stores every commit's parents, its tree, and a generation number in a compact table. Commands like git log, and finding the merge base we will need for merging, get much faster on big repositories.

## s18 · Ep 02 · When gc runs
> gc --auto thresholds: 6,700 loose objects, 50 packs.
> Source: git-config gc.auto (default 6700), gc.autoPackLimit (default 50).
You rarely run gc yourself. Many everyday commands finish by calling git gc dash dash auto, which does nothing unless there is work to do. The default triggers are about sixty seven hundred loose objects, or more than fifty separate packs. Then git packs the loose objects, or merges the packs into one, quietly in the background.

## s19 · Ep 02 · Packs on the wire
> Fetch and push send a pack built on the fly: only the objects the other side lacks.
> Source: gitprotocol-pack documentation.
Packs are also how git talks to other repositories. When you clone, fetch, or push, the two sides first work out which objects the other is missing. Then the sender builds a pack of exactly those objects, with deltas, and streams it across. We will look at that conversation in detail in episode nine.

## s20 · Ep 02 · Partial clone
> clone --filter=blob:none: 80 objects and 12 KiB instead of 121; a promisor pack; blobs fetched on demand.
> Source: demo partial_in_pack, partial_kib, partial_promisor, in_pack, size_pack_kib.
Packs even let you skip things. Clone our demo with filter blob none, and git fetches every commit and tree but no file contents. That is eighty objects and twelve kilobytes instead of one hundred twenty one. The pack is marked as a promisor: git trusts that the server can supply the missing blobs, and fetches each one the first time you actually need it.

## s21 · Ep 02 · Recap
> Loose objects -> pack + idx + rev; deltas, chains, windows, fan-out, binary search. Next: the index.
> Source: this episode.
So, loose objects are simple but wasteful. Git gc packs them into one file, stores most of them as tiny deltas against similar objects, newest whole and older ones as recipes, and builds an index with a fan-out table so any object is a few steps away. That is how forty versions became seventy two kilobytes. Next time, episode three: the index, the staging area, and what git add really does.
