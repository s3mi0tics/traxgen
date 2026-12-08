# s58-t41 — repair: probe_hidden_miss imports STANDARD_SQUARE from boards

**Status:** OPEN

**In one paragraph:** (written at close)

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

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
