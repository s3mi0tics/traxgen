# s57-t1 — a goal point per (kind, rotation), and the piece-centre map ships

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Measure, from frames on disk, where the app draws each goal piece (GOAL_RAIL, GOAL_BASIN) at each rotation relative to its cell's piece-centre point; then ship s55-t54's piece-centre map with those per-rotation goal points so one in-goal radius separates every labelled finish from every labelled miss.
- **Scope:** traxgen/ring_board.py,traxgen/trail.py,scripts/score_trail_maps.py,tests/test_score_trail_maps.py,tests/test_ring_board.py,tests/test_trail.py,scripts/measure_goal_points.py,tests/test_measure_goal_points.py,scripts/probe_board_screen.py,tests/test_probe_board_screen.py
- **Budget:** 4 hours, no renders (frames on disk only).
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `trail.py` judges a goal by a point per (kind, rotation) under the piece-centre map; `score_trail_maps.py` scores every labelled run under the old and new reader; the full suite passes with no labelled-set test skipped.
  3. *Miss cases:* a radius chosen that passes the script's 117 runs but fails a suite test the script skips (s56-t1's failure, #93); a goal offset fitted on the same runs it is scored on with no held-out check; a test skipped because frames are missing; a verdict flip unnoticed; a rotation with no measurement given a guessed offset without saying so.
  4. *Reads:* `TKLKNFJGT3`'s ring-board frames and manifest under `screenshots/ring_board/`; `screenshots/trail_cases/s54t7_dataset.json`; `screenshots/height_pieces/cases.json`; `screenshots/deliver/*/deliver.json` and frames; the suite's output with its skip count.
  5. *Check:* the score script's table (finish and miss distance ranges per goal kind, verdict flips counted, the margin between the widest finish and the nearest miss) and the full suite passing with zero skips in the labelled-set tests.
- **Outcomes declared before any live run:** Offline, declared anyway. (a) The 28 split ring-board rails give side-4 rails within ~5 px of the piece-centre point and sides 1 and 2 about 30 px off (s55-t62). (b) With per-rotation goal points, `AE9JFGXT6M` and `FJ3Q3YSONC`'s finish ends fall under 25 px and `I4BA3N5V6Y`'s miss stays over 30, so a gap of at least 5 px opens. (c) No labelled verdict flips. If (b) fails, the gap is the finding and the swap stops.

## Close

_written at close_
