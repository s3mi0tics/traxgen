# s55-t32 — the search places a level: launch pad, drop piece, catch below, ground route

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** with `levels=True` (`generate --search --levels`), a route may start on a transparent level, as s55-t26 measured:
  - the launch pad at the level's centre;
  - beside it, on the level, a DROP or SPIRAL turned to take the marble from the pad;
  - a CATCH 6 below in the same cell, out by its side 2;
  - then the ground route as before.

  The ground route stays out from under the level and its pillars. Opt-in, so every pinned output stays.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `traxgen/__main__.py`, `tests/test_main.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 75 minutes of building; one probe boot of 4 level courses, judged by burst and frames. The trail reader refuses them (s55-t27), and `deliver` hands out only trail finishes (#42), so this is a measurement, not a delivery.
- **Done check:**
  1. *Step:* `Route.level`, the level candidates, `course_of` building the level and pillars, the flags.
  2. *True after:* level routes exist; each is VALID by the checker and strictly valid against Colby's set; pinned outputs are unchanged; the full suite is green; the live level courses finish by burst.
  3. *Miss cases:* a ground piece under the level; a pillar on a used cell; the pad off the level's footprint.
  4. *Reads:* tests, and the frames and bursts of the live run.
  5. *Check:* tests and the full suite, then bursts plus one frame.
- **Outcomes declared before any live run:** at least 3 of 4 finish by burst.
