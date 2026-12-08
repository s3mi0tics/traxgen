# s58-t49 — item 16: render_course keeps the tap time and frame times

**Status:** DONE

**In one paragraph:** A render run now records when play was tapped and when each frame was taken, on the same clock the probe uses. The result and the sidecar both carry it. No live run was made.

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

- **What happened:** I added a `PlayClock` (tap time, frame times) and a `watch_play_run_timed` that returns it. `watch_play_run` keeps its old two-part answer, so no old caller changed. `render_course` puts the clock on `RenderResult.play_clock`. The script copies it into the sidecar as `tap_time` and `frame_times`.
- **What changed:** `traxgen/android.py`, `scripts/render_course.py`, `tests/test_render_finish.py`, `tests/test_render_course_script.py`. The two "not exposed" lines for these fields are gone from the sidecar's list.
- **Evidence:** `affected_tests --base 304b838 --run`: 1524 passed, 80 skipped. ruff clean on the four files. `task_check`: `s58-t49: in scope -- 4 files changed since open commit 304b838, all declared`. Tests pin both fields on a fake render, the empty case when play never ran, and an old sidecar without the keys.
- **Decisions made inside the task:** The clock is the probe's: seconds from the moment the before-play capture returned, tap time read after the tap returned, each frame time read after its capture returned. One frame time per frame in the list (all frames captured; only the last is saved to disk). Added a new function instead of changing the return shape of `watch_play_run`, which many tests unpack as two parts.
- **For the record:** Plan item 16's leftover "`tap_time` and `frame_times` in `RenderResult`" is done. Sidecars from before this task lack both keys: read with `.get("tap_time")` and `.get("frame_times", [])`. `SIDECAR_VERSION` stays 1 (adding a field does not bump it). Not run live, so the first live `render_course --detect-finish` is the real proof; `scripts.piece_timing` should then accept its sidecars (not checked here, outside scope).
- **Friction:** I used one heredoc in the worktree despite the note; it ran fine.
- **Next:** One live `render_course --detect-finish` run, then check `piece_timing` reads the sidecar's clock.
