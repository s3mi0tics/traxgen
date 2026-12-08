# s58-t58 — the validator's rail limit by length (branch only)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Put s58-t47's length rule (fits all 39 live rails; CELL between 12.075 and 12.647) into the validator's STRAIGHT-rail check on a branch, with the edge board's two outcomes left to set CELL, for Colby: it changes which rails the search may place.
- **Scope:** `traxgen/validator.py`, `tests/test_validator.py`, `traxgen/heights.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* replace the drop-limit check for STRAIGHT rails with the length rule (CELL and STRETCH as named constants, citing s58-t47), keeping the rail-kind bands.
  2. *True after:* all 39 live rails get their measured verdict; the corpus count of flagged rails and the search's route count are reported before and after.
  3. *Miss cases:* the old limit still applied somewhere; CELL set past the measured range; the branch merged.
  4. *Reads:* s58-t21, t29, t43, t47 reports, `scripts/probe_rail_limit.py`'s rail table, the corpus.
  5. *Check:* a test walks the 39-rail table through the validator, and the report has the before/after counts.
- **Outcomes declared before any live run:** none; the edge board `9JFXHJKODZ` will pin CELL when played.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
