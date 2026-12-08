# s58-t32 — the render sidecar names the steps that polled

**Status:** DONE

**In one paragraph:** The render sidecar now has a `polled_steps` list. It names each polled step of the load, how long it waited, how many polls it took, and how it ended, including timeouts. It is tested offline only.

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

- **What happened:** Each polled step now tells a callback how it ended, before it returns or raises. The sidecar collects those into a new `polled_steps` list.
- **What changed:** `traxgen/android.py` gains `PolledStep` (step, seconds, polls, outcome) and an `on_step` argument on `wait_for_screen`, `wait_for_stable_frame`, `open_share_link`, `load_course` and `render_course`. `scripts/render_course.py` adds the `polled_steps` field. Three test files gain 8 tests. Existing fields are untouched; the sidecar version stays 1.
- **Evidence:** 91 tests pass in the three scope files, run serially. Ruff is clean on the changed files. A link render reports `link-dialog` then `the course after loaded_track_hex`, each with its waits. Timeouts and a silent device report their step too. task_check: `s58-t32: in scope -- 6 files changed since open commit 602e228, all declared`.
- **Decisions made inside the task:** Outcomes are `matched` or `settled`, `timeout`, and `device_silent`. The main-menu wait is not added: `menu_arrivals` already covers it. A retried run keeps the steps of every attempt, in order.
- **For the record:** Sidecars written before s58-t32 have no `polled_steps`; read it with `.get("polled_steps", [])`. Adding a field does not bump `SIDECAR_VERSION`. Not run live, as declared.
- **Friction:** None beyond the worktree refusing heredocs.
- **Next:** The first live render should show both steps in its sidecar. A main-menu timeout is still seen only through failed-attempt notes.
