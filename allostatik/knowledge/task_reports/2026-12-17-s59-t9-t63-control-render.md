# s59-t9 — merge s58-t63's polling fix after a live control render

**Status:** STOPPED -- needs Colby: free the Mac's memory (quit Docker Desktop, whose VM holds 10 GB, or restart the Mac), then run the control render again; outcome (c) fired twice, so there is no verdict on `s58-t63`.

**In one paragraph:** The polling fix merged cleanly and its tests pass, but the live check never got as far as the course. Both tries booted the emulator and then GraviTrax died as it launched, the pattern of #70 under memory pressure. Then Claude Code itself stopped the second try, and the keep-awake command, because the Mac ran critically low on memory. So nothing is known yet about whether the fix renders the control right, and `s58-t63` stays off main.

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

- **What happened:** 01:19, try 1: cold boot in 54.1 s, all five device checks passed; the app's process died at launch (`ActivityManager: Process com.ravensburger.gravitrax (pid 1612) has died: fg TOP`), the main-menu wait timed out on the launcher after 90 s, and the next launch (`monkey`) timed out. 01:22, try 2 (the declared retry): the boot passed again and the launch timed out again; Claude Code then stopped the run for low system memory. Swap stood at 15.6 to 15.8 GB of 16 to 17 GB through both; load average 22 to 43; Docker Desktop's VM (10 GB, 10 CPUs) was at about 175% CPU.
- **What changed:** Branch `s59-t9` only: the merge of `s58-t63` (f5311e8). Main is unchanged; nothing merged.
- **Evidence:** `s59-t9: in scope -- 5 files changed since open commit 06016f7, all declared`; affected tests on the merge: 1600 passed, 81 skipped; the render sidecar `screenshots/rendered_KN6F459ZR3.json` (exit_code 3) and two device-evidence files under `screenshots/device_evidence/20261217-0121*.txt` in this worktree; no rendered frame exists to hash.
- **Decisions made inside the task:** Ran the first try under load rather than waiting for s59-t4, since t63's fix is meant to survive a slow load; the failure came before the load step it fixes. Did not restart either stopped command, as Claude Code's note asks. Did not play the failure chime: Colby is asleep and asked for a morning report.
- **For the record:** #70 fired again (s59, 2026-12-17 01:19): the app died at first launch at 15.6 GB swap. Claude Code (claude-max) reaps background commands when the Mac runs critically low on memory, and a night is a background command, so a night cannot run on a Mac this full.
- **Friction:** None in the routine.
- **Next:** Colby frees memory; then `uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-placement` from a checkout with `s58-t63` merged, and merge if the frame hashes `6a0e12a3...`.
