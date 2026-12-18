# s59-t25 — the control render for s58-t63, again, on a Mac with memory free

**Status:** DONE -- outcome (a): the control rendered byte-identical and active on the first try; `s58-t63` merges to main.

**In one paragraph:** With the Mac restarted and swap at 0.8 GB, the control render that died twice in s59-t9 went through on its first attempt. The boot took 22.6 s, the main menu came at 26.6 s, the link dialog matched in 1.3 s, and the polled course wait settled after 18.6 s. The frame hashes `6a0e12a33937ef1d1366ab6843e6c9f6`, the same bytes as s36, s37 and s39, and the play button reads active. So the polling fix renders the control exactly as before, and it merges.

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

## Close

- **What happened:** 12:01, swap 0.78 of 2.0 GB, 45% free. One render: `boot_completed in 22.6s`; `main menu after 26.6s (8 polls, distance 3.017)`; polled steps `link-dialog` 1.265 s matched, `the course after loaded_track_hex` 18.585 s, 11 polls, settled; `play button: active`; exit 0; emulator down after 5.2 s.
- **What changed:** `s58-t63` merged onto main (its four files and its report), through this branch.
- **Evidence:** `md5 -q screenshots/rendered_KN6F459ZR3.png` (worktree) = `6a0e12a33937ef1d1366ab6843e6c9f6`. Affected tests on the merge: 1748 passed, 87 skipped. `s59-t25: in scope -- 5 files changed since open commit f6b7f2b, all declared`.
- **Decisions made inside the task:** Merged `s58-t63` onto today's main rather than reusing s59-t9's branch, which sat on an older main; the render then tested the code that would land.
- **For the record:**
  - Plan order step 4 done: `s58-t63` merged after a live control render hashed `6a0e12a3...` (s59-t25). Plan item 3's *s58* line: the fix is no longer on a branch.
  - #70: with swap near 0 the same boot that died twice at 15.6 GB went through first time; the evidence is the pair s59-t9 / s59-t25.
  - The preflight saw a second device attached, never driven: `26021FDF6001SE` (a USB phone). The serial pin (D101) kept the harness on `emulator-5554`.
- **Friction:** None.
- **Next:** the proof night on main with `s58-t63`.
