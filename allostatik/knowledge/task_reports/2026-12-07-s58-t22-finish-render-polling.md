# s58-t22 — finish s58-t12: polling with a green suite

**Status:** OPEN

**In one paragraph:** (written at close)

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

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
