# s55-t8 — the search places switches and ends at a goal basin too

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** the route search uses every piece the checker has a measured rule for:
  - SWITCH_LEFT and SWITCH_RIGHT as middle pieces, for one marble (D103, D104);
  - GOAL_BASIN as a goal (D113, entrances 0, 2, 4).

  A palette or set holding them gets courses with them. Then a deliver run checks them live.
- **Scope:** `traxgen/route_search.py`, `tests/test_route_search.py`, `traxgen/__main__.py`, `tests/test_main.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Budget:** one hour of building; one deliver boot with up to 8 switch-or-basin candidates, plus 3 runs of `XW2JAT3SDX` (#38) in a probe boot.
- **Done check:**
  1. *Step:* add the switches to `MIDDLE_TRACKS` and GOAL_BASIN to the goals, and give the order a kind rank so the old kinds keep their old relative order.
  2. *True after:*
     - a curve-and-cross-only inventory finds the s52 routes in the s52 order (the pinned digest);
     - the default `generate --search` course is unchanged, or the change is named here;
     - every switch or basin route the search keeps is VALID by the checker;
     - a deliver run on a palette with switches and the basin hands out codes finished by trail.
  3. *Miss cases:*
     - The pinned tests are loosened instead of keeping their meaning.
     - A switch entered by its holding side is offered.
     - A basin is offered at a rotation whose entrance doesn't face the marble.
  4. *Reads:* the pinned digest, `check_course` on every new route, and the deliver manifest.
  5. *Check:* the tests, then the live manifest's verdicts.
- **Outcomes declared before any live run:**
  - Deliver with `--pieces STARTER=1,GOAL_RAIL=1,GOAL_BASIN=1,CURVE=6,SWITCH_LEFT=2,SWITCH_RIGHT=2`, spread over the longest routes:
    - at least half the candidates finish by trail;
    - every switch candidate's trail passes through its switch;
    - none ends in a goal by trail while the checker said VALID and the marble was held in a switch (that would be a contradiction).
  - `XW2JAT3SDX` × 3 (#38): no prediction.
