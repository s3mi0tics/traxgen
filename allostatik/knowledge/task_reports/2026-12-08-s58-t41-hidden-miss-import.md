# s58-t41 — repair: probe_hidden_miss imports STANDARD_SQUARE from boards

**Status:** DONE

**In one paragraph:** `scripts/probe_hidden_miss.py` imports `STANDARD_SQUARE` from `traxgen.boards`, so s58-t30's tests pass on main again.

## Open (written before the work)

- **Goal:** s58-t30 branched before s58-t34 moved `STANDARD_SQUARE` to `traxgen/boards.py`, so its test errors on main; point its import at the new module.
- **Scope:** `scripts/probe_hidden_miss.py`.
- **Budget:** 10 minutes, no renders.
- **Done check:**
  1. *Step:* change the import.
  2. *True after:* `tests/test_probe_hidden_miss.py` passes on main and no file imports `STANDARD_SQUARE` from `traxgen.plates`.
  3. *Miss cases:* a shim added to plates; the test skipped.
  4. *Reads:* the test file, grep.
  5. *Check:* 12 passed, and the grep for the old import is empty.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** s58-t30 branched at 9760647, before s58-t34 moved the constant; the merge brought an import of a name that no longer exists. Changed the import; ruff re-sorted the block.
- **What changed:** `scripts/probe_hidden_miss.py`.
- **Evidence:** `s58-t41: in scope -- 1 files changed since open commit 6877fc5, all declared`; 12 passed; grep for the old import empty.
- **Decisions made inside the task:** none.
- **For the record:** the main session's merge helper wrote s58-t30's TASK-CLOSED although its tests errored after the merge (the test output went through `tail`, whose exit was read); the helper now stops before TASK-CLOSED when the merged tests fail.
- **Friction:** none.
- **Next:** none.
