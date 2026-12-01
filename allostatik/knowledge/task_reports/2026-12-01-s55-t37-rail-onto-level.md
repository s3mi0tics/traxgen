# s55-t37 — the search: a raised launch pad's rail falling onto a drop piece on a level

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** with `levels=True` and `rails=True`, a route may start off the level: the launch pad on stackers DROP_GAP + 1 or + 2 up, and a short rail falling 1 or 2 onto a drop piece at the level's edge. Then the CATCH below and the ground route, as before. That is the layout s55-t28 played to a finish 6 of 6 times.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`.
- **Budget:** 45 minutes, then one deliver boot of 4 such courses, judged by burst (#42).
- **Done check:**
  1. *Step:* `Route.level_tiles` (which tiles stand on the level); the rail-fed level start; `_with_level` raising the base pad and writing the rail.
  2. *True after:* rail-fed level routes exist, each VALID by the checker and strictly valid against the set. The adjacent level routes are unchanged. The full suite is green. The live courses finish by burst.
  3. *Miss cases:*
     - A flat rail onto the level (s55-t26's bounce).
     - The rail passing over a level cell.
     - The pad on the level's footprint.
  4. *Reads:* tests and bursts.
  5. *Check:* tests, the full suite, bursts.
- **Outcomes declared before any live run:** at least 3 of 4 finish by burst.
