# s55-t12 — the checker learns straight rails and tile heights

**Status:** OPEN

**In one paragraph:** _written at close_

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
