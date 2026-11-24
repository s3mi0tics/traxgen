# s53-t1 — render_course tries the launch twice inside one boot

**Status:** DONE

**In one paragraph:** `render_course` now tries twice in the same boot whenever it resets the app first (`--fresh` or `--reset-first`), the way `probe_finish_frames` has since s41. A failed first attempt prints its error and notes, and under `--fresh` saves the phone's evidence before the retry relaunches the app. A pass on the retry says `passed on attempt 2`. Only automation errors are retried, so a bug still surfaces, and a render with no reset still gets one attempt. Built and tested offline. The live proof is s53-t2.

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

## Close

- **What happened:** I added `ATTEMPTS = 2`, `_attempt()` and `_keep_evidence()` to `scripts/render_course.py`. The `--fresh` path runs the attempts inside the one `session()`, so there is still one boot. The last failure goes up as before, so under `--fresh` the session saves its evidence, and the exit code is still 3. Five new tests fake `render_course` and `session`.
- **What changed:** `scripts/render_course.py`, `tests/test_render_course_script.py`.
- **Evidence:** `s53-t1: in scope -- 2 files changed since open commit a1f9ff8, all declared`. Full suite: 1270 passed, 1 deselected. Ruff check is clean on both files. The test file wasn't `ruff format`-clean before this task either, so I left formatting alone.
- **Decisions made inside the task:**
  - The retry applies whenever the app is reset, not only with `--fresh`, because `--reset-first` starts each attempt from a relaunch too.
  - Two attempts, fixed, the same as the probe. A flag would have no user yet.
  - No adversarial panel: two files, offline only, and a clean revert undoes it.
- **For the record:**
  - `plan.md` order step (1): built. The live proof is s53-t2.
  - `plan.md` item 18's open note: s52-t17's "both failed renders exited 0" was read through a pipe (#77). The code returns 3 on an automation failure, and these tests pin it.
- **Friction:** none.
- **Next:** s53-t2, the live control render `KN6F459ZR3 --fresh --detect-validity --detect-finish`, on a Mac with memory freed. That needs Colby.
