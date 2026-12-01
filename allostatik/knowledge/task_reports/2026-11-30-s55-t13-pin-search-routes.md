# s55-t13 — pin `scripts/search_routes` to the s52 kinds (s55-t8's regression)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `tests/test_search_routes.py::test_the_manifest_lists_the_picks` has failed since s55-t8: the route search learned switches and the goal basin, so the s52 script's count went from 1473 to 3895. Pin the script to the kinds it was written for (STARTER, CURVE, CROSS, GOAL_RAIL), as s55-t9 did for `probe_trail_cases`.
- **Scope:** `scripts/search_routes.py`, `tests/test_search_routes.py`.
- **Budget:** 15 minutes, with no renders.
- **Done check:**
  1. *Step:* narrow the inventory the script searches.
  2. *True after:* the count is 1473 again and the picks are unchanged; **the full suite is green**.
  3. *Miss cases:* the test's pinned number is loosened instead.
  4. *Reads:* the existing test.
  5. *Check:* the full suite, with 0 failed.
- **Outcomes declared before any live run:** none, because there is no live run.
