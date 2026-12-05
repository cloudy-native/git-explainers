# Short: Why is a rename free?

Vertical Short, 1080x1920, silent draft 1 (2026-11-26). Cut from episode 01, scenes s12 and s20.
Hashes from demo/ep01.py via demo/out/ep01.json.

## s01 · Ep 01 · Why is a rename free?
> Opens on the question (visible from frame 0, doubles as the cover). Blob card, two trees pointing at it.
> Source: demo t1, t2, hellopy blob (b376c99), c2 commit output.
Why does renaming a file in git cost almost nothing? Because git never stores a file's name with its content. The bytes live in a blob, named by their own hash, b three seven six c nine nine. Names live somewhere else, in a tree. Rename hello dot py to greet dot py, and git writes one new tree, where the new name points at the very same blob. The content is reused, not copied. That is content addressing, the heart of how git works. The full episode goes all the way down to the bytes.
