# s58-t32 — the render sidecar names the steps that polled

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** `render_course`'s JSON sidecar says which steps polled and how long each waited, the check slot s58-t28 could not meet.
- **Scope:** `traxgen/android.py`, `scripts/render_course.py`, `tests/test_render_finish.py`, `tests/test_render_course_script.py`, `tests/test_android_polling.py`.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* `RenderResult` carries a list of polled steps (name, seconds waited, polls, outcome); the sidecar writes it.
  2. *True after:* a render through the link load writes both polled steps (the "Load track" dialog and the still course frame) with their waits.
  3. *Miss cases:* a step recorded only on success; a timeout recorded without its step name; older sidecars failing to read.
  4. *Reads:* the tests' fake adb runs.
  5. *Check:* tests show both steps in the sidecar on success, the timed-out step named on failure, and an old sidecar still readable.
- **Outcomes declared before any live run:** none, because there is no live run in this task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
