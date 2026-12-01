# s55-t33 — the search places the cannon: a route that climbs

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** the CANNON becomes a middle piece, in by side 2 and out by 5 (D114). With rails on, a route may leave a cannon by a rail that climbs 6 over 3 cells or runs flat over 2 (s55-t26, s55-t30). Heights are shifted so the lowest piece stands on the ground. That is the first generated course in which the marble goes up.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** 60 minutes, then one deliver boot of 4 climbing courses.
- **Done check:**
  1. *Step:* CANNON in `MIDDLE_TRACKS` and `RAIL_SOURCES` with its own rail pairs; heights shifted to the ground.
  2. *True after:*
     - climbing routes exist, each VALID and strictly valid against the set;
     - the default search's first course is unchanged;
     - the full suite is green;
     - deliver hands out climbing courses that finished by trail.
  3. *Miss cases:*
     - A climb from a piece that is not a cannon.
     - A height below the ground.
     - A cannon entered by any side but 2.
  4. *Reads:* tests and the deliver manifest.
  5. *Check:* tests, the full suite, the live manifest.
- **Outcomes declared before any live run:** `deliver --with-climb` (4 candidates, each with a climbing cannon rail): at least 3 of 4 finish by trail.
