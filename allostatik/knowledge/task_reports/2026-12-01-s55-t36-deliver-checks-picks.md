# s55-t36 — deliver checks only the routes it picks

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `deliver.candidates` runs `search`, which checks every route (`check_course` plus `validate`, the cost), and only then spreads `n` picks. At two rails that is about 6 minutes for 1.2 million routes. Instead, spread over the unchecked candidates, which almost all pass (route_search's own docstring), and check from each pick's place forward until one passes. The picks then cost `n` checks plus the misses.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 30 minutes, with no renders.
- **Done check:**
  1. *Step:* `spread` takes a validity check and skips forward; `candidates` feeds it unchecked routes.
  2. *True after:* every pick is VALID and strictly valid; the picks still reach `n` different pads; the two-rail candidate time drops by at least half; the full suite is green.
  3. *Miss cases:* an invalid pick slips through; two picks are the same route.
  4. *Reads:* tests, and timings before and after.
  5. *Check:* tests, plus `time` on the same call before and after.
- **Outcomes declared before any live run:** none, because there is no live run.
