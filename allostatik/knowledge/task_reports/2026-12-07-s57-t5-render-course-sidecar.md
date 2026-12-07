# s57-t5 — render_course writes a JSON sidecar (plan item 16, part)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `scripts/render_course.py` writes a JSON sidecar beside its frames for every run: share code, course sha256 when `--course` is given, `app_version`, play-button reading, finish verdict with its trail ends and burst, menu arrival, and exit code.
- **Scope:** scripts/render_course.py,tests/test_render_course_script.py,tests/test_render_finish.py
- **Budget:** 2 hours, no renders (tests use the existing fakes).
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* every exit path that has a code writes one sidecar, failures included; tests cover a pass, a refused screen and a finish run.
  3. *Miss cases:* a sidecar written only on success; a field the result already carries left out; the sidecar's path depending on the working directory.
  4. *Reads:* `scripts/render_course.py`, `traxgen/android.py`'s `RenderResult`, the tests' fakes.
  5. *Check:* the render_course test files passing, with one test per exit path that asserts the sidecar's fields.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
