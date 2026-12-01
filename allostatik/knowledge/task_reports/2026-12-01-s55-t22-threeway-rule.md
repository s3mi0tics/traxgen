# s55-t22 — THREEWAY into the checker and the search

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `track_graph.PIECE_RULES[THREEWAY]` is `tracks_rule({1: 5, 2: 5, 3: 5, 5: 2})` (s55-t21), and the route search places it as a middle piece. Tests that used THREEWAY as "a piece with no rule" switch to SPIRAL, which still has none.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`, `traxgen/route_search.py`, `tests/test_route_search.py`.
- **Budget:** 45 minutes, then one deliver boot with THREEWAY routes.
- **Done check:**
  1. *Step:* the rule, the registry entries and the kind rank.
  2. *True after:*
     - The THREEWAY ring board, rebuilt one ring at a time, reads in the checker as the app played it.
     - The search finds THREEWAY routes, all VALID.
     - The default search course is unchanged.
     - The full suite is green.
     - A deliver run with `--with THREEWAY` hands out codes finished by trail.
  3. *Miss cases:* the swapped tests lose their meaning; the default course changes.
  4. *Reads:* the ring board manifest, the tests, and the deliver manifest.
  5. *Check:* the tests, the full suite, the live manifest.
- **Outcomes declared before any live run:** `deliver --with THREEWAY --count 3 --candidates 6`: at least 5 of 6 finish by trail.
