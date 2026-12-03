# s56-t1 — a piece-centre screen map replaces STANDARD_SQUARE_SCREEN

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** replace `ring_board.STANDARD_SQUARE_SCREEN` (a ring-centroid fit, s46-t3) with the piece-centre map s55-t54 fitted on the basin calibration square and s55-t66 confirmed with goal rails, then re-check `trail.IN_GOAL_PX` against every labelled run on disk.
- **Scope:** traxgen/ring_board.py, traxgen/trail.py, scripts/score_trail_maps.py, tests/test_score_trail_maps.py, tests/test_ring_board.py, tests/test_trail.py, scripts/probe_board_screen.py, tests/test_probe_board_screen.py.
- **Budget:** 90 minutes, no renders (everything reads frames already on disk).
- **Done check:**
  1. *Step:* swap the map; score every labelled run's goal distance under the old and the new map.
  2. *True after:* `screen_position` returns the piece-centre map's point; a script prints, per labelled run, its label, its verdict and its goal distance under both maps; every labelled-set test in the suite passes.
  3. *Miss cases:* the constant changed but a labelled verdict flipped unnoticed (a test skipped because its frames are missing counts as unnoticed); `IN_GOAL_PX` left or changed without the distances that justify it; a ring-board layout changed by `under_toolbar` without saying so.
  4. *Reads:* `screenshots/trail_cases/s54t7_dataset.json`, `screenshots/height_pieces/cases.json`, `screenshots/deliver/*/deliver.json` and their frames; the full suite's output, with its skip count.
  5. *Check:* the score script's table (finish and miss distance ranges under each map, verdict flips counted) and the full suite passing with no labelled-set test skipped.
- **Outcomes declared before any run** (offline, but declared all the same): under the new map (a) no labelled verdict flips; (b) finished ends sit closer to their goal's point on average, by roughly 10-15 px (s55-t62 measured (-14, -11) off the old map); (c) the widest finished-end distance drops well under 45 px, so the margin between finishes and misses grows. If (a) fails, the swap stops and the flip is the finding.
