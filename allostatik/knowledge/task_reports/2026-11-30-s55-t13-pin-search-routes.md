# s55-t13 — pin `scripts/search_routes` to the s52 kinds (s55-t8's regression)

**Status:** DONE

**In one paragraph:** `scripts/search_routes` searches `SEARCH_SET`, Colby's set narrowed to the s52 kinds, so its count is 1473 again and its picks are unchanged. The full suite is green: 1477 passed, 0 failed. That closes s55-t8's regression.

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

## Close

- **What changed:** `scripts/search_routes.py` (`S52_KINDS`, `SEARCH_SET`). `tests/test_search_routes.py` is unchanged; its pinned 1473 holds again.
- **Evidence:** `task_check`: in scope. Full suite: 1477 passed, 1 deselected, 0 failed.
- **Decisions made inside the task:** none.
- **For the record:** see s55-t12's observation on running the full suite before closing a task that changes a library's output.
- **Friction:** none.
- **Next:** s55-t14, the route search places raised launch pads with a rail.
