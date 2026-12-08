# s58-t12 — item 3: render_course polls instead of sleeping, on a branch

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Replace `render_course`'s fixed sleeps with polls (plan item 3), on a branch that merges only after a live run calibrates it.
- **Scope:** `traxgen/android.py`, `tests/test_android_polling.py`, `tests/test_render_finish.py`, `tests/test_load_course.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* each fixed wait in `WAITS` that `render_course` uses becomes a poll with a bound: `wait_for_node` where `uiautomator` can see the screen, `wait_for_stable_frame` where only pixels can (the Unity surface), keeping the frame guard and the foreground guard.
  2. *True after:* no `render_course` step sleeps a fixed time except as a poll interval; each poll reports which step timed out; `FRAME_STABILITY_TOLERANCE` has a value chosen from frames on disk, with the frames named.
  3. *Miss cases:* a poll with no bound; tolerance left at 0.0, which never passes on an animating screen; a guard removed because the poll "covers" it; three truncated frames in a row read as a device death during a load.
  4. *Reads:* frames under `screenshots/` from s57 and s58 renders (pairs taken while a course loads), the tests.
  5. *Check:* the tests drive each poll with fake frames (still, animating, truncated, never settling) and fail when a bound or guard is removed; the report names the live command that would calibrate it.
- **Outcomes declared before any live run:** none here; the branch is not merged until a live run passes.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
