# s55-t37 — the search: a raised launch pad's rail falling onto a drop piece on a level

**Status:** DONE

**In one paragraph:** with levels and rails on, the search now also starts a route off the level: the launch pad on stackers 7 or 8 up, its short rail falling 1 or 2 onto a DROP or SPIRAL at the level's edge, then the CATCH below and the ground route. That gives 71,616 candidates at depth 3, every sampled one VALID. The **first live run loaded 4 empty boards**. Two bugs of mine: the drop piece could sit on a pillar's corner cell, and the rail's level end named the baseplate, because a variable was overwritten. Fixed, and pinned by a test. The **second run: 4 of 4 finished by burst** (19-36 sparkles), not handed out (#42). The checker called the broken courses VALID too, a gap (#43). The full suite is green: 1598.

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

## Close

- **What changed:** `traxgen/route_search.py` (`Route.level_tiles`, `rail_fed_level`, `LEVEL_RAIL_FALLS`, `_with_level` raising base tiles and writing rails to the level), `tests/test_route_search.py` (3 tests).
- **Evidence:**
  - `task_check`: in scope. Full suite: 1598 passed, 327 s.
  - First live run, `screenshots/deliver/20261201-035316/`: placement inactive, the board empty (`empty_board.png`).
  - Fixed run, `screenshots/deliver/20261201-035839/deliver.json`: J3SD8BBGEF 33, VH7HQDYHX7 36, VOLDWBSUF3 19, VO7GUW9ONK 31 sparkles. All finished by burst; the trail was refused (CATCH, DROP).
- **Declared outcome:** at least 3 of 4: met by the second run (4 of 4). The first run was a construction failure, not a course outcome.
- **Decisions made inside the task:** the first run is reported, not hidden; its empty boards are the evidence for #43.
- **For the record:**
  - `plan.md`, new #43: the checker does not refuse a piece on a level cell over a pillar, or a rail whose end names a retainer that holds no tile there. Both gave empty boards in the app, and the checker said VALID. *Cheap test:* rebuild the first run's c1 and assert UNMEASURED or INVALID.
  - `observations.md`: a name reused in one function, an existing local with the same name, silently turned a membership test into a test against the wrong object. The live run, not the unit tests, caught it, because the tests only checked VALID, which the checker could not refute. Test what the app needs (the rail's retainer) and not only what the checker says.
- **Friction:** none.
- **Next:** the session close.
