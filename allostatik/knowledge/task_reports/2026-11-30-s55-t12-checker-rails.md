# s55-t12 — the checker learns straight rails and tile heights

**Status:** DONE

**In one paragraph:** `check_course` now walks STRAIGHT rails and knows tile heights:

- A rail running down or flat within its length's limit (5, 7 and 8 small stackers for lengths 2, 3 and 4) carries the marble to the piece at its far end.
- A rail past its limit is no connection, so no marble loads.
- A rising rail is a connection that dead-ends.

Every rail test the app played in s55-t10 and t11, rebuilt alone, reads as it played: 14 VALID, two over-limit `no marble loads`, and the rising one `rail rises`. `MEASURED_FINISHES` is still reproduced. Pieces side by side at different heights, other rail kinds, rail ends off a layer or above the ground port, pillars, stacked cells and raised layers stay UNMEASURED. `tile_heights` moved to `traxgen/heights.py`, and the trail reader uses it from there.

## Open (written before the work)

- **Goal:** `check_course` walks STRAIGHT rails and knows each tile's height, from s55-t10 and t11's measurements:
  - Within the length's limit (2, 3 or 4 cells: drop up to 5, 7 or 8 small stackers), a rail carries the marble down or flat to the piece at its far end.
  - Past the limit, the app does not draw the rail, so it is no connection.
  - A rising rail does not carry the marble.

  Pieces beside each other at different heights, pillars, stacked cells, raised layers, a rail end on a pillar, a rail end above y = 0.27, and other rail kinds all stay UNMEASURED.
- **Scope:** `traxgen/heights.py` (new; `tile_heights` moves there so the checker need not import the trail reader), `traxgen/trail.py`, `traxgen/track_graph.py`, `tests/test_track_graph.py`, `tests/test_heights.py`.
- **Budget:** 90 minutes, with no renders.
- **Done check:**
  1. *Step:* rails resolved to world (cell, side) pairs; heights per cell; the walk crosses rails.
  2. *True after:* every s55-t10 and t11 course reads as the app played it:
     - each rail_board test, alone on a board with its pad and basin: VALID when it finished, INVALID when it did not or no marble loaded;
     - probe_rails A to D: VALID;
     - `MEASURED_FINISHES` is still reproduced, and the suite is green.
  3. *Miss cases:*
     - The rule is tested only on synthetic courses.
     - Over-limit reads VALID.
     - A rising rail reads VALID.
     - A course with a pillar reads anything but UNMEASURED.
  4. *Reads:* the rail_board and probe_rails manifests and courses, rebuilt by their scripts (sha256 equal to the manifests).
  5. *Check:* a test rebuilds every measured rail test, checks each alone, and compares with the live verdict recorded in s55-t10 and t11's reports.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Added `_rails` (world cell and side to the far end's cell, side and length, or a reason to refuse), `_side_by_side_at_two_heights`, and `_Walk._across` (rail first, else the neighbour). `_unmodelled` no longer refuses rails.
  - A rising rail counts as a connection, because the app loaded a marble onto one (s55-t11, L2d-2). It then dead-ends.
- **What changed:** `traxgen/heights.py` (new), `traxgen/trail.py`, `traxgen/track_graph.py`, `tests/test_track_graph.py`, `tests/test_heights.py` (new).
- **Evidence:**
  - `task_check`: in scope. 40 rail and height tests passed (`-k "rail or height or heights or marble"`).
  - Mutations:
    - limits loosened to 9: 2 tests fail;
    - rising allowed: 1 test fails.
  - Full suite: 1476 passed, 1 failed, `tests/test_search_routes.py::test_the_manifest_lists_the_picks`. It fails the same way with this task's changes stashed. It is **s55-t8's regression**: `scripts/search_routes` now finds switch and basin routes, 3895 against its pinned 1473. s55-t8 closed on the search tests alone, not the full suite.
- **Decisions made inside the task:**
  - Rails are measured from STARTER into GOAL_BASIN and CURVE only. The rule applies to any piece with a rule at either end, on the reading that every passive piece's rail port is at y = 0.27 (corpus). That is a generalisation, labelled here.
  - Side-by-side pieces at two heights read UNMEASURED rather than "no connection".
- **For the record:**
  - `decisions.md`: the rail rule (s55-t11's measurement, s55-t12's encoding).
  - `observations.md`: s55-t8 closed without the full suite and broke a test in a script it didn't touch. A task that changes a library's output must run the full suite before close, not the tests of the files it changed.
- **Friction:** the task routine's close names `task_check` but not the suite. The suite is the cheap test for "did I break what I didn't touch".
- **Next:** s55-t13, fix `search_routes`' pinned manifest test (s55-t8's regression). Then s55-t14, the route search places raised pads and rails.
