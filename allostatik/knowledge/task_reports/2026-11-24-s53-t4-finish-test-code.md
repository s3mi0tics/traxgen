# s53-t4 — the finish CLI test renders a code that is no control

**Status:** OPEN

**In one paragraph:** _written at close_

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
