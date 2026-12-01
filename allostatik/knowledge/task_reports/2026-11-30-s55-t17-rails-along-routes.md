# s55-t17 — rails along a route: out of a raised curve, onto a cross or a switch

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** with rails on, a route may take a rail out of the launch pad **or out of any CURVE along it**, as measured in s55-t15's out_of_curve and flat_between, up to `max_rails` rails. A rail may land on a CURVE, CROSS, SWITCH_LEFT, SWITCH_RIGHT or GOAL_BASIN (s55-t10, t11, t15). Each piece stands at the sum of the drops still ahead of it. Pieces side by side share a height, which the checker requires.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `traxgen/__main__.py`, `tests/test_main.py`.
- **Budget:** one hour of building; one deliver boot of 6 two-rail candidates.
- **Done check:**
  1. *Step:* `Route.rails` (with `Route.rail` kept for the launch rail); heights from the drops ahead; a rail branch after each CURVE; `max_rails`.
  2. *True after:*
     - every rail route the search keeps is VALID and strictly valid against the set;
     - routes with two rails exist and are VALID;
     - without rails, every output is unchanged;
     - the full suite is green;
     - a deliver run of two-rail courses hands out codes finished by trail.
  3. *Miss cases:*
     - A rail out of a piece no run has measured a rail leaving (anything but STARTER and CURVE).
     - Heights that do not add up, so neighbours differ and the checker says UNMEASURED, filtered silently: count them.
     - A search too slow to use.
  4. *Reads:* tests, timing and the deliver manifest.
  5. *Check:* the tests, the full suite and the live manifest.
- **Outcomes declared before any live run:** `deliver --with-rail --max-rails 2`, with candidates holding two rails: at least 4 of 6 finish by trail. A rail out of a raised curve was measured once, so this is the first time a stack of two drops is tried.
