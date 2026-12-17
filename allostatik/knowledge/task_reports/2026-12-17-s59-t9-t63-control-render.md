# s59-t9 — merge s58-t63's polling fix after a live control render

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Merge `s58-t63` (a timed-out course wait retries the load instead of capturing) onto main in a worktree, run the control `KN6F459ZR3` live with `render_course --fresh` from that worktree, and merge to main only if the rendered frame hashes `6a0e12a33937ef1d1366ab6843e6c9f6` (plan order step 4, part of the s59 goal Colby approved).
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_load_course.py`, `tests/test_render_finish.py`
- **Budget:** two renders at most; 30 minutes.
- **Done check:**
  1. *Step:* merge `s58-t63`; run its affected tests with `-n 2`; with no test suite running anywhere, run `uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement` from the worktree.
  2. *True after:* the render's sidecar names the frame and its hash; main holds `s58-t63` only if the hash matches.
  3. *Miss cases:* merged on a passing test suite alone; merged on a render whose hash differs; a dead boot read as a pass.
  4. *Reads:* the render's sidecar and rendered frame under the worktree's `screenshots/`, `s58-t63`'s report.
  5. *Check:* `md5 -q` of the rendered frame equals `6a0e12a33937ef1d1366ab6843e6c9f6`, quoted in the report.
- **Outcomes declared before any live run:** (a) the frame hashes `6a0e12a3...` and the placement reads active: merge. (b) the app reaches the course and the hash differs: do not merge; keep the frame and say what differs. (c) the boot dies or the main menu never comes: one retry; a second failure gives no verdict, and the night runs on main without `s58-t63`.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
