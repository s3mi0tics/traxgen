# s58-t15 — live: the six level misses and the #39 rail pairs

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Play s58-t4's six level misses and s58-t11's four #39 codes in one boot, judge the misses, and read the #39 pairs' before-play frames.
- **Scope:** nothing beyond the ledger and this report; frames land under `screenshots/` (gitignored). Runs from its own worktree at the open commit, so merges onto main cannot change its code mid-run.
- **Budget:** 2 boots, 40 minutes.
- **Done check:**
  1. *Step:* `uv run python -m scripts.probe_finish_frames --link 9SJW2ZA42P CW3BIWSK74 NZUU3NTSFF VPV5546NC4 YPMGLTUFEB OFCZ3TSZ3I EC5F4HNDRB CZOMTA9ZEM PIY8D8HQN4 PB4SYG47BG`, then `uv run python -m scripts.probe_level_miss --judge`, then the before-play frames of each #39 pair side by side.
  2. *True after:* each level miss has a graded verdict, one is named as the planted level miss to pin (on a branch), and #39 has a reading.
  3. *Miss cases:* a level miss graded finished and still pinned; a pair compared on a frame taken after play; a load that failed counted as a reading.
  4. *Reads:* each code's `frames.json` and `before.png` under `screenshots/finish_frames/`, `probe_level_miss --judge`'s output, `screenshots/corpus_rails/pairs.json`.
  5. *Check:* the judge prints a verdict for all six and none is finished, and both #39 pairs have a before-play frame on disk for each side.
- **Outcomes declared before any live run:** none of the six level misses is graded finished, and at least four read "not finished" by trail (s58-t4's expectations; `YPMGLTUFEB` is expected unread, the burst deciding). For #39: if each pair's before-play frames match around the named rails' cells, the app saves those rails and does not draw them; if they differ, the app draws a rail far past its limit and the validator's limit is wrong for those rails.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
