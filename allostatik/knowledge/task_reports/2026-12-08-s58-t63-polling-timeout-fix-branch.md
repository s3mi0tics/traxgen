# s58-t63 — the polled course wait must not capture after a timeout (branch only)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** At 01:53 the grader alarm stopped the night: the control rendered with the wrong hash because s58-t12's wait for a still course frame timed out and the render went on to capture a panel sliding in at the top right. Find what that panel is and why the frame never held still, and make a timed-out wait retry the load rather than capture; on a branch, since it can only merge after a live render of the control, and live runs wait for Colby.
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_render_finish.py`, `tests/test_load_course.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* read the frames in `screenshots/deliver/20261208-014102/grader/KN6F459ZR3/` (before, rendered, the timeout frame) and the polled waits of tonight's other control renders; say what moves at the top right and for how long; change the timeout path so it raises (and the load retries) instead of capturing.
  2. *True after:* a test built from tonight's frames fails on main's code and passes on the branch; the report states the cause, the fix, and the revert option (undo s58-t28's merge) with its cost.
  3. *Miss cases:* the tolerance loosened until the panel counts as still; the timeout path still capturing on some branch of the code; the branch merged.
  4. *Reads:* the frames above, tonight's other grader folders under `screenshots/deliver/20261208-*/grader/KN6F459ZR3/`, `traxgen/android.py`.
  5. *Check:* the new test fails on the open commit and passes on the branch; `affected_tests` passes.
- **Outcomes declared before any live run:** none; the live proof is a later task, after Colby's word.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
