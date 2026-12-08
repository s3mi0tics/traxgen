# s58-t22 — finish s58-t12: polling with a green suite

**Status:** DONE

**In one paragraph:** s58-t12's polling branch is merged here and the full suite is green. The only change was the test fake, which now serves by phase instead of by screencap parity.

## Open (written before the work)

- **Goal:** Bring s58-t12's polling branch (STOPPED on scope) to a green full suite by fixing the test fake that assumes two screencaps per attempt; the branch still merges to main only after a live render of the control.
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_render_finish.py`, `tests/test_load_course.py`, `tests/test_probe_plate_boundary.py` (s58-t12's files arrive by merging its branch; this task declares them because they will show as changed).
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* merge branch `s58-t12` (514a358) into this task's branch; change `_ScriptedAdb` in `tests/test_probe_plate_boundary.py` to serve the menu until an attempt's first tap and that attempt's frame after it.
  2. *True after:* the full suite passes with the polling code in.
  3. *Miss cases:* the five tests skipped or deleted rather than fixed; the polling code edited to suit the fake; the fake made to pass anything.
  4. *Reads:* the full suite; the five tests that failed in s58-t12's report.
  5. *Check:* the full suite passes, the five named tests run and pass, and reverting the fake's change makes them fail again.
- **Outcomes declared before any live run:** none; the live proof (`render_course KN6F459ZR3 --fresh --detect-finish` hashing to `6a0e12a3...`) is a later task.

## Close

- **What happened:** I merged s58-t12 and rewrote the test fake. The five tests that failed now pass. Putting the old fake back makes the same five fail again, so the fix is what did it. The polling code in `traxgen/android.py` was fine and I did not touch it.
- **What changed:** Only `_ScriptedAdb` in `tests/test_probe_plate_boundary.py`. It used to serve the menu on even screencaps and the course frame on odd ones. Now it serves the menu from each force-stop until that attempt's first tap, then that attempt's frame (the last frame repeats). Polls can take any number of screencaps.
- **Evidence:** the four scoped test files, serially: 106 passed. Revert check: with the old fake, 5 failed and 26 passed in `test_probe_plate_boundary.py` (the five named in s58-t12); with the fix restored they pass. Full suite (`-n 2`): 2005 passed, 70 skipped. `task_check`: `s58-t22: in scope -- 7 files changed since open commit 90769ee, all declared`.
- **Decisions made inside the task:** Attempts are counted by `force-stop`, which `reset_first` runs once per attempt. "First tap" is any `input tap`.
- **For the record:** s58-t12's STOPPED question is answered: the fake was the only problem. The branch still needs the live render of `KN6F459ZR3` (must hash to `6a0e12a3...`) before it merges to main.
- **Friction:** none beyond the worktree's shell rules.
- **Next:** the live proof, `uv run python -m scripts.render_course KN6F459ZR3 --fresh --detect-finish`, then merge to main.
