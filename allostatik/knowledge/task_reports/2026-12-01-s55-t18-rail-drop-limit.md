# s55-t18 — the validator flags a rail past its drop limit

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** a new rule, RAIL_DROP_LIMIT. A STRAIGHT rail whose two ends' heights differ by more than its length's limit (5, 7, 8 small stackers for lengths 2, 3, 4) is an ERROR, because the app does not draw it (s55-t11). Heights are tile heights plus the port's height on its face, `(y - 0.27) / 0.36` small stackers. Ends on pillars or balconies, and ends on a cell with no tile, are skipped (heights unknown).
- **Scope:** `traxgen/validator.py`, `tests/test_validator.py`.
- **Budget:** 30 minutes, with no renders.
- **Done check:**
  1. *Step:* the rule, registered.
  2. *True after:*
     - s55-t11's two over-limit tests are ERRORs, and its 14 within-limit tests are not;
     - the rule's firings across the corpus are counted and each one is explained;
     - the full suite is green.
  3. *Miss cases:*
     - The corpus has app-saved courses past the limit that the app plays, which would make the rule wrong. Count them before choosing ERROR over WARNING.
  4. *Reads:* the corpus at `~/Claude/Projects/traxgen-corpus/raw`.
  5. *Check:* the firing count over the corpus, then tests.
- **Outcomes declared before any live run:** none, because there is no live run.
