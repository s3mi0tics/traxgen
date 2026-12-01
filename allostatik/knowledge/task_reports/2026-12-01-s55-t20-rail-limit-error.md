# s55-t20 — RAIL_DROP_LIMIT is an ERROR from one past the limit

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s55-t19 measured that the app draws no rail one past its limit, so the validator's WARNING at limit+1 becomes an ERROR.
- **Scope:** `traxgen/validator.py`, `tests/test_validator.py`, `tests/test_rail_board.py`.
- **Budget:** 15 minutes.
- **Done check:**
  1. *Step:* one severity, and tests that expect it.
  2. *True after:* limit+1 and limit+2 are both ERRORs, the limit itself is silent, and the full suite is green.
  3. *Miss cases:* the boundary at the limit itself flags.
  4. *Reads:* tests.
  5. *Check:* the full suite.
- **Outcomes declared before any live run:** none, because there is no live run.
