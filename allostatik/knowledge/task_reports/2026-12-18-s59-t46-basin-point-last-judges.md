# s59-t46 — the last four judges and score_trail_maps read basins where they are drawn

**Status:** DONE

**In one paragraph:** The last four probe judges now pass their basins to `trail.read`, so each reads a GOAL_BASIN where it is drawn: `rail_board`, `rail_landings` and `probe_rail_limit` pass `layout.basins`, and `height_pieces` passes its goals, which are all basins. `score_trail_maps.PIECE_CENTRE` no longer holds a copy of `BASIN_SCREEN`'s numbers. It takes its map from `trail.piece_point`. BASIN_SCREEN's numbers now appear in `traxgen/trail.py` only. On the saved runs, three `height_pieces --judge` verdicts change from not finished to finished, all within 3.1 px of the 45 px cut, on level boards where the deciding reader gives no verdict. No other judge changes a verdict. Distances to basins shrink on most rail-board finishes. `score_trail_maps` is byte-identical before and after.

## Open (written before the work)

- **Goal:** Close s59-t41's two leftovers: `scripts/rail_board.py`, `scripts/rail_landings.py`, `scripts/height_pieces.py` and `scripts/probe_rail_limit.py` pass their basins to `trail.read` (or call `trail.piece_point`) so basins are read where they are drawn; `scripts/score_trail_maps.py` drops its copy of `BASIN_SCREEN`'s numbers and uses `trail.piece_point`.
- **Scope:** `scripts/rail_board.py`, `tests/test_rail_board.py`, `scripts/rail_landings.py`, `tests/test_rail_landings.py`, `scripts/height_pieces.py`, `tests/test_height_pieces.py`, `scripts/probe_rail_limit.py`, `tests/test_probe_rail_limit.py`, `scripts/score_trail_maps.py`, `tests/test_score_trail_maps.py`
- **Budget:** 60 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* each judge passes basins the way s59-t41's in-scope judges do; score_trail_maps uses `piece_point`; re-run each judge on its saved runs before and after (before = the open commit exported with `git archive`), and `score_trail_maps`.
  2. *True after:* no copy of BASIN_SCREEN's numbers outside `traxgen/trail.py` (`grep` shows it); each judge's verdicts before/after listed, every change explained.
  3. *Miss cases:* a judge left on the ring point; a verdict change not listed.
  4. *Reads:* s59-t41's report, For the record (a) and (b); `traxgen/trail.py` `piece_point`, `TrailLayout.goal_point`.
  5. *Check:* affected tests pass with `-n 1`; the before/after diffs quoted.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  1. **The four judges.** `rail_board.judge`, `rail_landings.judge` and `probe_rail_limit.judge` call `read(..., basins=layout.basins)`, as s59-t41's `probe_threeway_rail` does. `height_pieces.judge_run` builds its goals from GOAL_BASIN tiles only, so it passes `basins=goals`.
  2. **score_trail_maps.** `PIECE_CENTRE`'s affine comes from `_basin_map()`, which reads `trail.piece_point(GOAL_BASIN, cell)` at three cells. `piece_point` stays the only reader of `BASIN_SCREEN`. The derived map differs from the old literal by at most 1.1e-13 px. The comments on `RING_CENTROID` and the module docstring said the ring-centroid column was "the reader as it ran before s56-t1". They now say that both maps place a basin where it is drawn (s59-t39 (a)).
  3. **Tests.** `tests/test_rail_board.py` gains `write_run_past_basin`, a one-frame synthetic run whose trail stops 32 px past the drawn basin, away from the ring-map point (s59-t41's `_past_the_basin`, by points). `rail_board`, `rail_landings` and `height_pieces` each gain `test_the_judge_reads_a_basin_where_it_is_drawn`. `test_score_trail_maps` gains a test that `PIECE_CENTRE` places each cell where `piece_point` draws a basin.
  4. **Before and after.** "Before" is c289fe4, exported with `git archive` to `t46-before/` in the scratchpad, with a `screenshots` symlink to the repo's. It ran with the worktree's venv from that folder, and each run printed `traxgen/trail.py`'s and `scripts/score_trail_maps.py`'s paths to confirm which code ran (driver `t46-judges.py`).

- **What changed:**
  - `scripts/rail_board.py`, `scripts/rail_landings.py`, `scripts/probe_rail_limit.py`, `scripts/height_pieces.py`: one `read` call each.
  - `scripts/score_trail_maps.py`: `_basin_map`, `PIECE_CENTRE`, two comments and the docstring.
  - `tests/test_rail_board.py`, `tests/test_rail_landings.py`, `tests/test_height_pieces.py`, `tests/test_score_trail_maps.py`: the tests above.
  - This report.

- **Evidence:**
  - Affected tests (`scripts.affected_tests --base c289fe4`, 23 files, `-n 1`): `823 passed in 370.25s`. junit: tests 823, failures 0, errors 0, skipped 0.
  - The three new judge tests fail on c289fe4's scripts (the new test files copied into the export) with the predicted disagreement: `L2d0dir0: not finished (57.0px from (-5, 4)); declared finished; match NO`, `into_cross: not finished (54.9px h0 from (-2, -1)); ... match NO`, `placement None, 52.1px from (-2, 3)`. The `PIECE_CENTRE` test passes on both, as a sync test should.
  - `grep -rlE "1265\.44|532\.84|81\.38|39\.17|60\.14"` over the worktree, excluding `.venv`, `screenshots` and `.git`, finds `traxgen/trail.py` and two historical task reports (s55-t54 and s55-t62, which record the fit). No other code holds the numbers.
  - **Verdicts that changed:** `height_pieces --judge` only. Each one is not finished before and finished after:
    - `spiral_side5_rail_fall1 KYDMT9PMV7`: 56.6 -> 41.9 px.
    - `three_entrance_funnel_side0_rail_fall1 9BSC9K42AV`: 61.2 -> 44.1 px.
    - `spiral_side5_rail_fall2 8SFIY9OLFT`: 60.6 -> 44.4 px.

    Why: each trail end is the same pixel before and after (`t46-height-ends.py`): (1444, 443), (1440, 431) and (1440, 436). Each lies left of basin (-2, 3), whose ring-map point is (1500.5, 440.1) and whose drawn point is (1484.1, 430.8). Moving the goal point 18.8 px up-left brings the ends inside the 45 px cut, by 0.6-3.1 px. The suite labels all six fall runs finished, by burst and by eye (`tests/test_trail.py::_level_runs`). So this pad-only judge now agrees with 8 of the 15 labelled height runs, where it agreed with 5 before. The flips are still weak evidence. These ends lie 41.9-44.4 px from the drawn basin, outside the 5.0-27.1 px of the verified basin finishes (s59-t41). The deciding reader also gives no verdict on all 15 height boards, before and after (`score_trail_maps --rows`, `old=None new=None`): the goal is drawn under the raised route.
  - **Distances that moved, verdicts unchanged:**
    - `height_pieces`: the three labelled misses (`_rail`) were false finishes before and still are, now farther from the basin. `drop_side2_rail` 30.2 -> 39.0, `spiral_side5_rail` 28.2 -> 36.2 and `three_entrance_funnel_side0_rail` 32.4 -> 42.5 px. Their ends lie right of the basin, at (1518-1525, 418-419). The other fall runs: `M3Y4W7F5R4` and `UMD6UMFA78` 48.5 -> 48.6 and `E9DENXBUH4` 61.5 -> 45.7 px, still not finished. `catch_side3_from_raised_curve` 56.6 -> 50.8, still not finished. The other seven finishes went from 8.5-33.4 to 11.7-17.9 px. Two of them, the three-entrance funnel `_adjacent` runs, got farther (8.5 -> 11.7).
    - `rail_board`: the 14 finishes went from 11.8-35.5 to 8.9-22.7 px. Two got farther and stayed in reach: `L2d2dir1` 20.2 -> 22.3 and `L2d2dir2` 11.8 -> 18.9. The negative `L2d-2dir0` went from 64.6 to 66.2 px and still reads not finished, which matches. The unread tests (no trail) are unchanged.
    - `rail_landings`: the five finishes went from 14.3-32.2 to 13.3-22.3 px. `into_switch_right` got farther (14.3 -> 22.3). `into_goal_rail` is still unread.
    - `probe_rail_limit --judge`: byte-identical. Its verdict reads only whether a pad has a trail, and the basins move only goal distances.
  - The before judges ran twice, once at the start and once after the after run. Both outputs were identical, and every judged run folder is the code's own folder, so no new run entered between them.
  - **`score_trail_maps --rows`**: byte-identical before and after, over 299 runs. The 1.1e-13 px residue moves nothing.
  - `measure_goal_points --rows`, which also reads `PIECE_CENTRE`, was not compared. Both runs were stopped after 84 minutes of CPU time with the Mac's load average at 90. `tests/test_measure_goal_points.py` passed.
  - `task_check`: `s59-t46: in scope -- 10 files changed since open commit c289fe4, all declared`.

- **Decisions made inside the task:**
  - `PIECE_CENTRE` is derived from `piece_point` and does not read `trail.BASIN_SCREEN` by name. This keeps s59-t41's rule that `piece_point` is its only reader. `measure_goal_points` reads `PIECE_CENTRE.affine`, so the constant stays an affine.
  - `height_pieces` passes `basins=goals`. It does not move to `trail_layout`, because that would change which trails the judge reads (relays, drops) as well as where it reads basins.
  - `probe_rail_limit` passes basins even though none of its printed lines depend on them, so a later line that prints distances cannot silently read the ring point.
  - The synthetic-run writer lives in `tests/test_rail_board.py` and is imported by the other two test files. The repo already imports between test modules (`tests.test_android_foreground`), and a new helper file would be outside the scope.
  - `RING_CENTROID` keeps its own literal of `STANDARD_SQUARE_SCREEN`, because the existing test already pins it to the library's map.

- **For the record:**
  - `plan.md`, *Named, not fixed*: s59-t41's (a) and (b) are done (s59-t46). Its (c) stands: `scripts/measure_goal_points.py:197` measures goal ends from `trail.screen_point` for every goal kind.
  - `plan.md`, *Named, not fixed*, new: `height_pieces --judge` reads with pads and goals only, with no relays, drops or hidden-goal test. On its level boards it calls the three labelled misses finished and three of six labelled finishes not finished. The deciding reader gives no verdict on all 15, so do not read these verdicts as findings.
  - `decisions.md`, amending s59-t41's row: every reader of a GOAL_BASIN now goes through `trail.piece_point`, including the four probe judges and `score_trail_maps.PIECE_CENTRE` (s59-t46). No verdict changed outside `height_pieces --judge`'s three marginal flips.

- **Friction:**
  - The budget was 60 minutes and the task took about 100. `score_trail_maps --rows` takes about 10 minutes for each side, and `measure_goal_points` did not finish (Evidence). The Mac's load average reached 90 while other work ran.
  - The open's done check names "each judge's `--judge` (or equivalent)". `measure_goal_points` is not a judge but consumes `PIECE_CENTRE`. The task tried to compare it, then stopped it, and says so above rather than claiming it.

- **Next:** a fresh reviewer on the diff, which is small, then s59-t41's (c) (`measure_goal_points`' goal points) if Colby wants it.
