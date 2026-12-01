# s55-t55 — deliver picks with `sample_routes`, spread over kinds too.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Wire s55-t41's `sample_routes` into `deliver.candidates`, keeping t40's `trail_readable` filter, and make the sampler vary the kinds it picks (s55-t51: 8 of 8 picks were curves only). Third wave of parallel work after Colby's "use it all".
- **Scope:** scripts/deliver.py, tests/test_deliver.py, traxgen/route_search.py, tests/test_route_search.py.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* deliver candidates in seconds at depth 3 with rails; picks spread over pads and kinds; pinned outputs unchanged.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.
