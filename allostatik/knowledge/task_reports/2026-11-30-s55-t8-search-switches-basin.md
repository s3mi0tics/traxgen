# s55-t8 — the search places switches and ends at a goal basin too

**Status:** DONE

**In one paragraph:** the route search now places SWITCH_LEFT and SWITCH_RIGHT as middle pieces and ends routes in a GOAL_BASIN as well as a GOAL_RAIL. A deliver run on a switch-and-basin palette played 8 candidates (5 with a switch, 4 ending in a basin) and **all 8 finished by trail**; 4 were handed out (`4RCQ2U2H7D`, `RH3NBOFXRM`, `AZDMC4ELTD`, `DLOVHEXY2M`). The first course `generate --search` hands out is unchanged (`48d867ff4505`); its second changed (`3a41de9d47a3` -> `0d35c43dbd7b`). With the s52 kinds alone, the s52 routes come out in the s52 order, digest unchanged. #38 is answered: `XW2JAT3SDX` finishes (burst 25, 11 and 31 sparkles on 3 runs), but the trail reads it unread each time, heading W against a NW catch, ends 9.2-15.2 px. The direction rule is conservative there, never a false finish.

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

## Close

- **What happened:**
  - `route_search`: the switches joined `MIDDLE_TRACKS`, using their measured one-marble tracks. A switch's holding side is `None` in its tracks, and `_steps` skips it.
  - GOAL_BASIN joined `GOALS` at `basin_rotation(travel)`, the lowest rotation whose way in faces the marble.
  - `order_key` ranks kinds by `KIND_RANK`, so the older kinds keep their relative order and the new ones sort after them.
  - `deliver --with` keeps only routes that hold one of the named kinds.
- **What changed:** `traxgen/route_search.py`, `tests/test_route_search.py`, `tests/test_main.py`, `scripts/deliver.py`, `tests/test_deliver.py`.
- **Evidence:**
  - `task_check`: in scope.
  - Tests: `tests/test_route_search.py` 21 passed; `tests/test_main.py` plus `tests/test_deliver.py` 48 passed.
  - Route counts: at depth 2, 24,082 routes (was 6,441): 12,055 basin, 12,027 rail; middle pieces CURVE 24,670, SWITCH_RIGHT 6,448, SWITCH_LEFT 6,417, CROSS 6,194. At depth 0, 540 routes (was 270).
  - Live deliver, `screenshots/deliver/20261130-221514/deliver.json`: c1 to c8 all finished by trail. Sparkles: 34, 3, 13, 25, 27, 33, 20, 34. c2 at 3 sparkles is a finish the burst alone would have missed.
  - #38's first probe boot died: the `monkey` launch timed out on all 6 attempts, load 9.45, swap 2.9 GB, 3 `bad color buffer` lines. The retry boot played 3 of 3.
- **Declared outcomes:**
  - At least half finish by trail: met, 8 of 8.
  - Every switch candidate's trail passes its switch: inferred, not read pixel by pixel. Each finish ends in the route's own goal, which only the route through the switch reaches.
  - No trail-finish with a held marble: met, 0.
- **Decisions made inside the task:**
  - A kind rank rather than `TileKind` value, so the default course stays the same.
  - One basin rotation per parity.
  - #38's direction rule is left alone: allowing the neighbouring direction would bring back NEJM79WSO7's false finish (heading 5 vs catch 0, also one step off).
- **Out of scope, found here:** `tests/test_probe_trail_cases.py` fails 3 tests. `probe_trail_cases.short_routes()` searches `TWO_PAD_SET`, which holds switches and a basin, so its two-pad cases change shape and no longer match the uploaded codes. Fixed in s55-t9 by pinning that script to its s54 kinds.
- **For the record:**
  - `plan.md`: the search places every piece the checker knows.
  - #38 is answered: XW2JAT3SDX finishes, and the trail rule reads it unread, the conservative side. A known limit of the direction rule: the final stretch along a curve can classify one direction off.
  - `decisions.md`, amend D118: switches and GOAL_BASIN are in the search, and `KIND_RANK` keeps the old kinds first.
- **Friction:** none.
- **Next:** s55-t9, pin `probe_trail_cases` to its s54 kinds.
