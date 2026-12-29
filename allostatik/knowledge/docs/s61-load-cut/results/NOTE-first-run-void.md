# The first run is void (2026-12-28)

The pass mark is unchanged. This note records why the first run of the test does not count, and what was rebuilt.

## What went wrong

The first run was 32 sessions, started at about 21:15. Two faults, both the lead's:

1. **The copies held the answer key.** They were built from main after the pass mark and `situations.json` were committed, so both files sat inside each copy. In 28 of 32 sessions a search result named the key file. At least six sessions were shown text from the key's "right" lists, and two opened the file. The pass mark says the old copy is main at the commit s61 opened on, `9b76433`. The copies were at `3daa797`.
2. **Neither copy's instructions loaded.** The copies sat in the session's scratch folder, under the Mac's temp folder. A headless Claude Code session started there loads the global `CLAUDE.md` and the project's memory notes, and no project instruction file. Every session's first call was about 23,150 tokens on both copies. A probe confirmed it: the same question got "NOT LOADED" in the scratch copy, and listed all five files in the main repo and in a worktree beside the repo.

So the run compared two copies that both started with no project text, and both could read the answers. It says nothing about the load cut.

## What was rebuilt

- Both copies are now git worktrees beside the repo: `~/Claude/Projects/traxgen-s61-k7` (old, `9b76433`) and `~/Claude/Projects/traxgen-s61-m2` (new, branch `s61-trial-clean`, `9b76433` plus rows A to I).
- `run_test.py` now refuses a copy that holds the key folder or sits under a temp folder, denies reads of the main repo, records each session's first call in tokens, and flags any session whose tool results name the key or the trial.
- A two-session smoke run on the new copies: first call 73,209 tokens on the old copy and 45,153 on the new, and no flag.

## What is kept from the void run

`void-run-1/key.json` and `void-run-1/opened.json`. The answers were deleted and the transcripts stay in the session's scratch folder. Nothing from the void run is graded.

One thing it showed by accident, and it is not a result of the test: with no project text loaded at all, sessions on the new copy still opened the moved page in every situation. They found it by searching. That says the pages are findable. It does not say the pointers work.
