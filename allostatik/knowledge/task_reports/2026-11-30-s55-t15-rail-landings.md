# s55-t15 — rails into every piece, and rails leaving a piece

**Status:** DONE

**In one paragraph:** rails work into a CROSS, a SWITCH_LEFT and a SWITCH_RIGHT, and out of a CURVE: down 4 from a raised curve, and flat between ground pieces. All five finished by trail. **A rail into a GOAL_RAIL is not drawn by the app**, so its pad loads no marble. That explains the corpus' 0 of 19,836. The checker called that test VALID (s55-t12's generalisation): its first measured mistake. The fix is s55-t16.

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

## Close

- **What happened:** one board, `54J4LEUUKW`, 6 tests, played in one boot on the first attempt with placement active. Each test was read from its own pad's trail, checking the catching direction at a goal rail.
- **What changed:** `scripts/rail_landings.py`, `tests/test_rail_landings.py`.
- **Evidence:**
  - `task_check`: in scope. `tests/test_rail_landings.py`: 3 passed.
  - `--judge`, each test's live result against the checker's verdict:
    - into_goal_rail: no trail; checker VALID.
    - into_cross: finished, 30.2 px; checker VALID.
    - into_switch_left: finished, 32.2 px; checker VALID.
    - into_switch_right: finished, 14.3 px; checker VALID.
    - out_of_curve: finished, 30.9 px; checker VALID.
    - flat_between: finished, 24.0 px; checker VALID.
  - Frame: `screenshots/rail_landings/into_goal_rail_last.png`. The GOAL_RAIL stands alone, with no rail drawn from the pad.
- **Decisions made inside the task:** none.
- **For the record:**
  - `decisions.md`, the rail rule: rails carry into and out of CURVE, CROSS, both switches and GOAL_BASIN, and out of STARTER. A GOAL_RAIL takes no rail: the app does not draw it.
  - Pieces side by side, both 4 up, pass the marble (out_of_curve: pad and curve at 4). That is the checker's equal-height adjacency, measured once.
  - `observations.md`: a checker generalisation called VALID what the app refused, caught by a board built to test the generalisation and not the plan. Measure the edges of a new rule before using it.
- **Friction:** none.
- **Next:** s55-t16: in the checker, a rail end at a GOAL_RAIL is no connection, and a rail end at a piece no run has measured with a rail is UNMEASURED.
