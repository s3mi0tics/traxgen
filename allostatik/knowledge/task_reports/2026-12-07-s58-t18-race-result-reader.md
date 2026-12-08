# s58-t18 — race result reader

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Read a race board's frames and say when each route's marble finished, so race mode has a measured spread instead of a predicted one.
- **Scope:** `scripts/race_result.py`, `tests/test_race_result.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* for each run of a board in `screenshots/race/race.json`, find each route's trail in each frame (by the route's cells through the screen map) and the frame time when it stopped growing inside its goal; print per route, per run, and the spread.
  2. *True after:* the script reports each route's finish time with its error bar from frame spacing, and says "unread" where a route's trail cannot be followed.
  3. *Miss cases:* trails of neighbouring routes counted for each other; a finish time taken from the burst, which is one celebration for the whole board (#66); runs with no `frame_times` treated as evenly spaced without saying so.
  4. *Reads:* frames and `frames.json` from multi-pad runs already on disk (e.g. `OGIVHBFRK7`'s, s50-t2), `traxgen/trail.py`'s trail finding, `ring_board.STANDARD_SQUARE_SCREEN`.
  5. *Check:* the tests run it on a saved multi-pad run and pin each route's finish frame, and on a synthetic case where two routes' trails touch.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
