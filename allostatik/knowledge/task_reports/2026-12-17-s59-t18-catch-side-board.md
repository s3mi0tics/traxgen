# s59-t18 — a board for rails into a CATCH's side, and `height_pieces.rail_cells`' endless loop

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Add the second CATCH unknown s59-t16 found but did not board (a rail running into a CATCH's side 2 from a higher piece) to the next night's plan, and fix `scripts/height_pieces.rail_cells`, which loops forever on a rail whose ends are not in a straight line.
- **Scope:** `scripts/height_pieces.py`, `tests/test_height_pieces.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/s60-unknowns.json`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes, no renders; at most 3 uploads; tests at `-n 1`.
- **Done check:**
  1. *Step:* make `rail_cells` refuse (raise) a rail whose ends are not in line, with a test; build the CATCH-side board and its control from Colby's set with the existing helpers, check it (UNMEASURED only on that one rule, `validate_strict` passes), upload, and add a probe round with a declared outcome to `s60-unknowns.json` and a paragraph to the doc.
  2. *True after:* `rail_cells` returns or raises on every input; the plan's dry run prints the new round; the board isolates its one rule.
  3. *Miss cases:* `rail_cells` changed for rails it handled before; the board's miss could be blamed on two unknowns; a round with no declared outcome.
  4. *Reads:* s59-t16's report and doc; `scripts/plan_unknowns.py`; `night --dry-run`.
  5. *Check:* the scope's tests pass at `-n 1`, and the report quotes the dry run.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
