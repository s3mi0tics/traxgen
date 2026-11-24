# s53-t1 — render_course tries the launch twice inside one boot

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** when the app is reset before the render (`--fresh` or `--reset-first`), `render_course` makes a second attempt in the same boot after a failed first one, as `probe_finish_frames` does, and prints each failed attempt with its notes.
- **Scope:** `scripts/render_course.py`, `tests/test_render_course_script.py`.
- **Budget:** 30 minutes, no renders (the live proof is s53-t2).
- **Done check:**
  1. *Step:* a two-attempt loop around the render in `scripts/render_course.py`; under `--fresh` a failed first attempt saves the phone's evidence before the retry resets the app.
  2. *True after:* a first attempt that raises `AndroidAutomationError` is followed by a second in the same boot; a pass on attempt 2 exits 0 and says which attempt passed; two failures exit 3 with both failures printed; without a reset there is one attempt, as before.
  3. *Miss cases:* the retry boots a second emulator (a new `session()` per attempt); a non-automation error (a bug) is retried and hidden; the first attempt's failure is swallowed with no line; a run without a reset retries from an unknown screen.
  4. *Reads:* `tests/test_render_course_script.py` with a faked `render_course` and a faked `session`, run under `uv run pytest`.
  5. *Check:* the tests pass and each miss case above has a test that fails if it happens, the session counted as entered once.
- **Outcomes declared before any live run:** none, because there is no live run.
