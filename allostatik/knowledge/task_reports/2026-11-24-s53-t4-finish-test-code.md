# s53-t4 — the finish CLI test renders a code that is no control

**Status:** DONE

**In one paragraph:** The finish CLI test now renders `ABC1234567` rather than the control code, so s53-t3's control check no longer reads its fake screenshot. The test still checks what it was written for. The full suite passes.

## Open (written before the work)

- **Goal:** `test_the_cli_passes_both_flags_and_prints_the_finish` stops failing on s53-t3's control check by rendering a code that is not in `CONTROLS`, so it keeps testing what it was written for: the flags and the finish line.
- **Scope:** `tests/test_render_finish.py`.
- **Budget:** 10 minutes.
- **Done check:**
  1. *Step:* give that test its own non-control code.
  2. *True after:* the full suite passes.
  3. *Miss cases:* the test passes because the control check was weakened rather than avoided (`traxgen/android.py` is not in scope, so it cannot be).
  4. *Reads:* the full `uv run pytest` run.
  5. *Check:* 0 failed in the full suite, and `task_check` shows only this file changed.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I changed both of that test's `script.main` calls to a non-control code and added a comment saying why.
- **What changed:** `tests/test_render_finish.py`.
- **Evidence:** `s53-t4: in scope -- 1 files changed since open commit d12881d, all declared`. Full suite: 1275 passed, 1 deselected. Ruff is clean.
- **Decisions made inside the task:** none.
- **For the record:** a correction to s53-t3's report, which is closed and so isn't edited. Its evidence line says `tests/test_render_course_script.py` had 14 passed. The run printed 13 (8 earlier tests and 5 from t3).
- **Friction:** none.
- **Next:** paused at Colby's word (packing up the Mac). The session is still open.
