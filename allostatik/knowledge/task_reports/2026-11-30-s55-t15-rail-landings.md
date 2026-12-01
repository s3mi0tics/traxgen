# s55-t15 — rails into every piece, and rails leaving a piece

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** extend the rail measurements beyond s55-t10 and t11, which played a rail from a launch pad into a GOAL_BASIN or a CURVE. On one board, each test as its own route:
  - **`into_goal_rail`:** pad (2 up), short rail, GOAL_RAIL turned to catch it.
  - **`into_cross`, `into_switch_left`, `into_switch_right`:** pad (2 up), short rail, the piece entered from the rail, then a GOAL_BASIN beside its way out.
  - **`out_of_curve`:** pad and CURVE side by side, both 4 up; a short rail drops 4 from the curve's way out to a GOAL_BASIN.
  - **`flat_between`:** pad and CURVE at ground; a flat short rail from the curve to a GOAL_BASIN.
- **Scope:** `scripts/rail_landings.py`, `tests/test_rail_landings.py`.
- **Budget:** one probe boot.
- **Outcomes declared before any live run:**
  - Placement active.
  - `into_cross`, `into_switch_left`, `into_switch_right`, `out_of_curve` and `flat_between` finish by trail.
  - `into_goal_rail`: no prediction. No corpus rail ends at a GOAL_RAIL.
- **Done check:**
  1. *Step:* build (the checker's verdict per test, alone, recorded beside it), upload, play, and read each pad's trail.
  2. *True after:* each test has a live verdict beside the checker's.
  3. *Miss cases:* tests close enough to claim each other's trails; a no-trail pad counted as a miss.
  4. *Reads:* frames, course and manifest.
  5. *Check:* `rail_landings --judge` prints, per test, the trail verdict, the checker's verdict and the declaration.
