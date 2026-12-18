# s59-t25 — the control render for s58-t63, again, on a Mac with memory free

**Status:** open

## Open (written before the work)

- **Goal:** Pick up s59-t9 (STOPPED for memory): merge `s58-t63` onto today's main in a worktree, run the control `KN6F459ZR3` live from it with `render_course --fresh`, and merge to main only if the rendered frame hashes `6a0e12a33937ef1d1366ab6843e6c9f6` (plan order step 4; Colby freed memory, morning item 1).
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_load_course.py`, `tests/test_render_finish.py`
- **Budget:** two renders at most; 30 minutes.
- **Done check:**
  1. *Step:* merge `s58-t63` onto main in worktree `s59-t25`; run its affected tests with `-n 2`; with no test suite running, run `uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement` from the worktree.
  2. *True after:* the sidecar names the frame; main holds `s58-t63` only if the frame hashes `6a0e12a3...` and placement reads active.
  3. *Miss cases:* merged on tests alone; merged on a differing hash; a dead boot read as a pass.
  4. *Reads:* the render's sidecar and frame under the worktree's `screenshots/`; swap before the boot.
  5. *Check:* `md5 -q` of the rendered frame equals `6a0e12a33937ef1d1366ab6843e6c9f6`, quoted here.
- **Outcomes declared before any live run:** (a) hash matches and placement active: merge. (b) the app reaches the course and the hash differs: do not merge; keep the frame, say what differs. (c) the boot dies or the menu never comes: one retry; a second failure gives no verdict and the night runs on main without `s58-t63`.
