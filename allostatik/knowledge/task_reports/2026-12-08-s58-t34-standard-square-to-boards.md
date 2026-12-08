# s58-t34 — item 7(b): STANDARD_SQUARE leaves plates.py

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Move `STANDARD_SQUARE` (how four plates sit together) out of `traxgen/plates.py` (which local cells each layer kind occupies) into `traxgen/boards.py`, migrating every caller in one change, with no shim (plan item 7(b)).
- **Scope:** `traxgen/boards.py`, and every file that names `STANDARD_SQUARE` at the open commit (the TASK-OPEN line lists them).
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* create `traxgen/boards.py` holding `STANDARD_SQUARE` (and anything that is about plate arrangement rather than a plate's own cells), update every import, delete the old definition.
  2. *True after:* `grep -rn "plates.STANDARD_SQUARE\|from traxgen.plates import.*STANDARD_SQUARE"` prints nothing; the full suite passes.
  3. *Miss cases:* a re-export left in `plates.py`; a caller missed because it imports `plates` and uses the attribute; a test deleted rather than updated.
  4. *Reads:* grep over `traxgen/`, `scripts/`, `tests/`; the full suite.
  5. *Check:* the grep is empty, the test count is unchanged, and the full suite passes with two workers.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
