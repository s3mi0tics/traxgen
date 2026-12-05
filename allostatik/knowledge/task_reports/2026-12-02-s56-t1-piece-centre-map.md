# s56-t1 — a piece-centre screen map replaces STANDARD_SQUARE_SCREEN

**Status:** FAILED — the piece-centre map does not ship: one point per cell cannot separate a finish from a miss at a goal rail, whose drawn centre moves with its rotation. Reverted on Colby's word (s56).

**In one paragraph:** s55-t54's piece-centre map was swapped in and scored on 117 runs on disk with a new script. It tightened every end: finished ends went from median 22.2 px / worst 38.9 to median 11.0 / worst 23.2, and with the in-goal radius cut from 45 to 28 px and the per-stacker raise re-derived, no verdict flipped. Then the suite's level and spiral tests, whose runs the script did not cover, broke it: two spiral finishes (`AE9JFGXT6M`, `FJ3Q3YSONC`) end 33.3 and 33.8 px from their goal rail, and the turned-goal miss `I4BA3N5V6Y` ends 33.7 px from its own. No single radius separates those. The old map plus 45 px separated them by accident of where its bias falls. Two level runs (s55-t37 c1, c2) also lost their drop hand-off, and one ring-board hidden-goal test shifted. The library is reverted; the scoring script stays as the measuring tool.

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

## Close

- **What happened:** swapped the map, scored, re-derived `RAISE_PX` (the two PROBOOK12 stacks agree to 0.004 px per stacker against the new map, against 0.1 before), set `IN_GOAL_PX` 28, and found no flips on the script's 117 runs. The suite's affected files then failed 5: the two tests pinning s46-t3's numbers (expected), the level runs (2 true finishes now not finished), the s55-t64 spiral runs (2 likewise), and the hidden-goal set. Diagnosed, stopped, asked; Colby chose to revert and measure a goal point per rotation first.
- **What changed:** `scripts/score_trail_maps.py` (new: scores every labelled run under two reader maps, each with its own radius and raise), `tests/test_score_trail_maps.py` (3 tests; one pins the shipped reader to the ring-centroid constants). `traxgen/ring_board.py` and `traxgen/trail.py` unchanged.
- **Evidence:** script, piece-centre map, 117 runs: `finished_max 23.2, finished_median 11.0, verdict flips: none`; ring-centroid: `38.9, 22.2`. Suite on the swap: `5 failed, 66 passed` in the four affected files. Suite on the revert: `1726 passed, 1 deselected in 404.72s`, no skips.
- **Declared outcomes:** (a) no flip: **failed**, through runs the script did not cover. (b) ends closer: met, 22.2 -> 11.0 px median. (c) margin grows: **failed**, finishes at 33.3-33.8 and a miss at 33.7.
- **Decisions made inside the task:** each map carries its own radius and raise in the script, so the old column is the reader as it ran. Deliver rows count only when their manifest judged by trail (88 of them).
- **For the record:**
  - `plan.md`, *What is true now*: the piece-centre map is right about the cell (finished ends median 11 px from its point, against 22 for the ring map) but does not ship, because a goal rail's drawn centre moves with its rotation (s55-t62: sides 1 and 2 sit about 30 px off) and one point per cell with one radius cannot separate the spiral finishes at 33.3-33.8 px from `I4BA3N5V6Y`'s miss at 33.7. Next: a goal point per (kind, rotation), from TKLKNFJGT3's 28 split goal rails (s55-t62), then redo the swap.
  - `observations.md` candidate: a scoring script's coverage is not the suite's: the swap passed 117 runs and failed 4 the script skipped because their manifests were judged by burst. Run the suite's labelled tests before reading a script's "no flips" as a pass.
  - `plan.md`, `E6YBPSFZ9B` (the level false miss): under the piece-centre map one of its trails ends 10.5 px from a goal, though it still reads not finished. A lead.
- **Friction:** the open commit had to be redone because D132/D133 sat uncommitted in `decisions.md`, which `task_check` would count against the task. Commit session writes before a `TASK-OPEN`.
- **Next:** s56-t2, goal points per (kind, rotation), offline.
