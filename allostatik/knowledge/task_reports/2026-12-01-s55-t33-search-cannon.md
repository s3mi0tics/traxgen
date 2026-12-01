# s55-t33 — the search places the cannon: a route that climbs

**Status:** DONE

**In one paragraph:** the search now places the CANNON: in by side 2, out by 5. With rails on, the cannon's side-5 rail climbs 6 over 3 cells or runs flat over 2, and heights shift so the lowest piece stands on the ground. That gives 3,463 climbing routes at depth 2. Live: **4 of 4 climbing courses finished by trail** (bursts 24-31), two of them landing on a raised switch or curve after the climb. `B92KBMOVAO` and `K79A43AGEK` were handed out. These are the first generated courses where the marble goes up. The default search course is unchanged, and the full suite is green: 1593.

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

## Close

- **What changed:**
  - `traxgen/route_search.py`: CANNON in `MIDDLE_TRACKS` and `RAIL_SOURCES`, `CANNON_RAILS`, `rail_out` choosing pairs by source, `Route.heights` shifted to the ground.
  - `scripts/deliver.py`: `--with-climb`.
  - `tests/test_route_search.py`: 3 tests.
- **Evidence:**
  - `task_check`: in scope. Full suite: 1593 passed, 346 s.
  - Live, `screenshots/deliver/20261201-031226/deliver.json`, the four courses:
    - c1: pad, curve, cannon, climb to a basin at 6;
    - c2: pad, cannon, climb to a SWITCH_LEFT at 6, then a GOAL_RAIL at 6;
    - c3: pad, cannon, climb to a CURVE at 6, then a basin at 6;
    - c4: pad, curve, cannon, climb to a basin at 6.

    All finished by trail and by burst.
- **Declared outcome:** at least 3 of 4: met, 4 of 4.
- **Decisions made inside the task:**
  - Only the measured cannon rails.
  - A climb lands on any rail landing piece, which the two raised-landing courses then measured once each.
- **For the record:**
  - `vision.md`: the generator builds courses that climb. Perpetual mode (Phase 3) needs exactly this energy-adding edge.
  - D114 amended: the cannon's climb (s55-t30), and its place in the search.
- **Friction:** none.
- **Next:** the session close.
