# s55-t16 — the checker: no rail into a goal rail, and rail ends only at measured pieces

**Status:** DONE

**In one paragraph:** the checker now says a rail to a GOAL_RAIL is no connection, so its launch pad loads no marble, as s55-t15 measured. A rail end at any piece outside `RAIL_PIECES` (STARTER, CURVE, CROSS, both switches, GOAL_BASIN) reads UNMEASURED. s55-t15's six tests, rebuilt alone, read as the app played them. The full suite is green: 1495.

## Open (written before the work)

- **Goal:** a rail end at a GOAL_RAIL is no connection, because the app does not draw that rail (s55-t15). A rail end at a piece no run has joined a rail to is UNMEASURED. The measured pieces are STARTER, CURVE, CROSS, SWITCH_LEFT, SWITCH_RIGHT and GOAL_BASIN.
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 30 minutes, with no renders.
- **Done check:**
  1. *Step:* add `RAIL_PIECES` and `RAIL_REFUSED`, and check them in `_rails` (or in the walk, where the tile is known).
  2. *True after:*
     - s55-t15's six tests, rebuilt alone, read as played: into_goal_rail INVALID, "no marble loads"; the other five VALID.
     - s55-t10 to t12's tests still read as played.
     - The full suite is green.
  3. *Miss cases:*
     - The goal-rail case is marked UNMEASURED instead of no connection, though it was measured.
     - A rail end on an empty cell is newly refused.
  4. *Reads:* rail_landings' rebuilt courses.
  5. *Check:* a parametrised test over s55-t15's tests against their live results, plus the full suite.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What changed:** `traxgen/track_graph.py` (`RAIL_PIECES`, `RAIL_REFUSED`, a kind check in `check_course`, the refusal in `_Walk._across`), `tests/test_track_graph.py` (7 new tests).
- **Evidence:**
  - `task_check`: in scope.
  - `tests/test_track_graph.py`: 99 passed. Full suite: 1495 passed, 0 failed.
- **Decisions made inside the task:** GOAL_RAIL is a measured refusal (no connection), not UNMEASURED.
- **For the record:** the rail rule's piece list, for D-row drafting (see s55-t15).
- **Friction:** none.
- **Next:** s55-t17: the search lands rails on CROSS and the switches too, and puts rails between middle pieces (raised runs).
