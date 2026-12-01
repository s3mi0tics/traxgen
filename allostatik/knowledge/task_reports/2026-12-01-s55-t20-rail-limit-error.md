# s55-t20 — RAIL_DROP_LIMIT is an ERROR from one past the limit

**Status:** DONE

**In one paragraph:** RAIL_DROP_LIMIT is now an ERROR for any STRAIGHT rail past its limit, one past included, as s55-t19 measured. Over the corpus this raises ERRORs in 8 app-saved courses (10 rails), which #39 now covers: either rails the app saved and does not draw, or heights this repo misreads. The full suite is green: 1513.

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

## Close

- **What changed:** `traxgen/validator.py` (one severity), `tests/test_validator.py`, `tests/test_rail_board.py`.
- **Evidence:** `task_check`: in scope. Full suite: 1513 passed, 0 failed.
- **Decisions made inside the task:** none.
- **For the record:**
  - #39 widens to all 8 corpus courses (see s55-t18's list). It is the first schema rule since s52-t14 that is not silent on the corpus.
  - Cheap test: load one by link (2JCPSXVBWQ) and look at the flagged rail.
- **Friction:** none.
- **Next:** the next piece family, or #39's cheap test.
