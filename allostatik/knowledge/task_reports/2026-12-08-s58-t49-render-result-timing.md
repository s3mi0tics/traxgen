# s58-t49 — item 16: render_course keeps the tap time and frame times

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** `RenderResult` and the render sidecar carry `tap_time` and `frame_times`, as `probe_finish_frames`' `frames.json` already does (s55-t59), so a `render_course` run can be timed like a probe run (plan item 16's leftover).
- **Scope:** `traxgen/android.py`, `scripts/render_course.py`, `tests/test_render_finish.py`, `tests/test_render_course_script.py`.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* record when play was tapped and when each frame after it was taken, on the same clock as `probe_finish_frames`, into `RenderResult` and the sidecar.
  2. *True after:* a fake render's sidecar has `tap_time` and one `frame_times` entry per frame kept.
  3. *Miss cases:* times on a different clock from the probe's; frame times for frames not kept; old sidecars failing to load.
  4. *Reads:* `scripts/probe_finish_frames.py` (its timing), the tests.
  5. *Check:* tests pin both fields on a fake render and read an old sidecar without them.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
