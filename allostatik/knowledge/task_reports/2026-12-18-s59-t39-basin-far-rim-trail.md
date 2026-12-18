# s59-t39 — why the trail reader calls the left BERNOULLI board a miss when the eye and the burst say it finished

**Status:** DONE

**In one paragraph:** The reader was wrong about where the basin is. It measured every goal from its cell's point on the ring map (`screen_position`), which was fitted on the ring board's goal rails (s46-t3). A GOAL_BASIN is drawn 20.4 to 22.5 px up and to the left of that point. The basin's lime floor centroid sits 1.4 to 2.4 px from s55-t54's basin calibration map on all three bernoulli boards. On `53BGHGUWAD` the marble came in from the down-right, crossed the floor and stopped at the far rim. That end is 23.3 px from the drawn basin, but 45.6 px from the point the reader used, against a 45.0 px cut. So the offset and the floor's radius added up and tipped the reading by 0.6 px. On the other two boards they partly cancel. The fix reads a GOAL_BASIN from where it is drawn (`BASIN_SCREEN`, the calibration map's numbers) and leaves `IN_GOAL_PX` at 45. Goal rails and launch pads keep the ring map. The three left-rail runs now read finished, at 23.3 to 23.8 px. No labelled miss moves (see Evidence).

## Open (written before the work)

- **Goal:** `53BGHGUWAD` (pad 6 up, a BERNOULLI_SMALL_LEFT rail falling 6 into a GOAL_BASIN at the board's E corner) read 'trail ends outside a goal' on all three runs (2026-12-18 12:28, and two replays at about 13:28), while the burst said finished (5, 25, 22 sparkles) and, by eye, run_1's last frame shows the trail crossing the basin floor and ending at its far rim inside the basin. Find why the reader says outside (the screen map at that corner, the basin's goal radius, the trail end at a rim, or the rail's last segment), and fix it on a branch if the reader is wrong, without turning any labelled miss into a finish.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`
- **Budget:** 90 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* measure where the reader puts the trail end and the basin for each of the three runs (pixels and distance), against the control `KSI4JZPSIC`'s runs; name the cause with numbers; if the reader is wrong, fix it with a test built from these frames that fails on main; run `scripts/eval_hidden_miss.py --all` and the labelled-run scorer before and after.
  2. *True after:* the cause is named with measured numbers; if fixed, the three left-rail runs read finished, the 15 labelled misses stay rejected, and every change on the 216 labelled runs on disk is listed.
  3. *Miss cases:* a radius widened until the case passes (a tuned fix); a fix that moves a labelled miss; reading the eye's verdict as evidence the reader is wrong without measuring where it put the end.
  4. *Reads:* `screenshots/finish_frames/53BGHGUWAD/` (the first run at the top level, run_1, run_2), `screenshots/finish_frames/KSI4JZPSIC/`, `traxgen/trail.py`, `scripts/read_trail_ends.py`, `scripts/plan_unknowns.py`'s `bernoulli` builder for the course.
  5. *Check:* affected tests pass with `-n 1`; the before/after labels quoted.

## Close

- **What happened:**
  1. **Measured the reader on all seven runs.** These are 53BGHGUWAD's three runs, R4TEGL8DMT's one and KSI4JZPSIC's three. Each run's trail is one joined trail, and the end-finder picks its tip correctly. For the left board the tip is at (1745, 417), (1745, 417) and (1745, 416). Those tips are 45.6, 45.6 and 46.1 px from the basin point the reader used, (1784.7, 439.5), against `IN_GOAL_PX` 45.0. On the control the ends are 31.5, 31.7 and 36.7 px from that point. On R4TEGL8DMT the end is 16.2 px away.
  2. **Measured where the basin is drawn.** The lime floor pixels of each `before.png` form one blob. The left board's blob has 1,656 px with its centroid at (1767.5, 428.5). The control's has 1,725 px at (1747.6, 489.4), and R4TEGL8DMT's has 1,656 px at (1830.6, 527.7). Each centroid is 20.4, 21.8 and 22.5 px from the ring-map point. Each is 2.0, 1.4 and 2.4 px from the point given by s55-t54's basin calibration map (`score_trail_maps.PIECE_CENTRE`). A crop of run_1's last frame shows the same thing. The ring-map point sits near the floor's down-right edge, and the trail stops at the far (up-left) rim, 25.2 px past the floor centroid.
  3. **Named the cause.** The reader judged a basin's ends from a point fitted on goal rails. That point sits 20 to 23 px down-right of where a basin is drawn. At (-5, 5) the two maps' points are 22.4 px apart. The marble entered from the down-right and stopped 23.3 px past the drawn point, in nearly the same direction, so the two distances add to 45.6 px. No other input was wrong. The screen map is right for what it was fitted on, the end-finder found the trail's real end, and the rail's last stretch is visible.
  4. **Fixed it from the geometry.** A GOAL_BASIN goal is now measured from `BASIN_SCREEN`, the calibration map's numbers, plus the same `RAISE_PX` per stacker. That applies in `read` and in `earlier_frames`. `IN_GOAL_PX` stays at 45. After the fix the left board's ends are 23.3, 23.3 and 23.8 px from the basin, the control's 13.1, 14.2 and 20.2, and R4TEGL8DMT's 21.2.
  5. **Scored the change.** Every labelled run was scored before and after with `deliver.judge`'s label, and `eval_hidden_miss --all` was run before and after.
- **What changed:**
  - `traxgen/trail.py`: `BASIN_SCREEN`; `goal_point(cell, height, *, basin)`; `TrailLayout.basins`, filled by `layout_and_hidden` from the course's GOAL_BASIN tiles; `read(..., basins=())`, which `judge_trail` passes; `earlier_frames` reads its single goal through `goal_point`; the module docstring.
  - `tests/test_trail.py`: two tests. `test_a_marble_stopped_anywhere_in_its_basin_reads_finished` runs over the three bernoulli boards' seven runs on disk, through `read_run`, and pins each course's sha256. `test_a_basin_is_measured_from_where_it_is_drawn_and_a_goal_rail_is_not` is synthetic: a trail stopping 32 px past the drawn basin, on the side away from the ring point, is a finish in a basin and a miss at any other goal.
  - This report.
- **Evidence:**
  - Before the fix, the new frames test fails on 53BGHGUWAD and passes on the other two boards. It was run against 9dfba00's reader with `-n 0`: `assert (False, '1 of...tside a goal') == (True, '1 of ...nd in a goal')`, `1 failed, 2 passed`. The synthetic test cannot import `goal_point` there.
  - Every labelled run (`score_trail_maps.labelled_runs()`, 244 runs: 228 finished, 16 missed), labelled as `deliver.judge` labels it:
    - before: finished 210 verified / 18 unverified valid; missed 16 rejected;
    - after: the same;
    - **labels changed 0, verdicts changed 0**, misses handed out 0 before and after.
  - Three reasons change, all on hidden-goal height boards labelled finished, whose label stays unverified valid: `spiral_side5_rail_fall1`, `three_entrance_funnel_side0_rail_fall1` and `spiral_side5_rail_fall2`. The text inside "(it read: ...)" goes from "end outside a goal" to "end in a goal".
  - Verified finishes ending at a basin (51 ends): before, 7.5 to 42.1 px from the goal point (median 24.0, widest `D3B6WBRLSQ`); after, 5.0 to 27.1 px (median 14.7, widest `XJHO5WY5VJ`).
  - The labelled misses' ends nearest a basin are the three hidden-goal height boards that only the rules reject. They move from 28.2-32.4 px to 36.2-42.5 px. They are inside 45 both before and after, they are goal-hidden, and they are rejected by the rules either way.
  - The nearest goal-rail misses are unchanged: `NEJM79WSO7` 8.4, `T4345FD3PA` 15.0 and `W8IEN7MG92` 25.7 px.
  - `eval_hidden_miss --all` (142 runs): the before and after outputs are byte-identical, `today finished 114/13/0   missed 0/0/15   misses handed out 0   misses caught only by the rules 5`.
  - Affected tests (`scripts.affected_tests --base 9dfba00`, 69 files, `-n 1`): `1895 passed in 519.72s`; junit tests 1895, failures 0, errors 0, skipped 0. The new frames test ran, not skipped.
  - `task_check`: `s59-t39: in scope -- 3 files changed since open commit 9dfba00, all declared`.
- **Decisions made inside the task:**
  - The basin's point moves, and the radius does not. The 45 px cut was not touched, and no constant was fitted to these runs. `BASIN_SCREEN` is s55-t54's map, measured on drawn basins, and the floor centroids confirm it to within 2.4 px.
  - Only GOAL_BASIN moves. Goal rails and launch pads keep the ring map. A goal rail's drawn centre moves with its rotation, and that is what stopped s56-t1's whole-map swap. A basin's does not move: s57-t1 measured BASIN 0's drawn point at (-1.0, +0.6) from this map.
  - `TrailLayout.basins` names the basins outright. It is not inferred from "a goal missing from `catches`". So synthetic layouts in the suite, whose goals have no kind, keep the ring point and their geometry.
  - `earlier_frames` reads a basin at the same point. It measures the same distance to the same goal, and that changed no labelled run.
  - `layout_and_hidden`'s hidden-goal test and `goals_under_level` still place a basin at the ring point. They compare the goal with pads, drop pieces and levels that are all read on the ring map, and moving them is a separate change. See For the record.
  - `RAISE_PX` (measured against the ring map) is applied to a raised basin too, rather than s56-t1's (0.07, -6.82) re-derived against the piece map. The two differ by about 0.8 px per small stacker. The labelled raised basins (6 stackers) all still read verified, at 12.8 to 19.8 px.
- **For the record:**
  - `decisions.md`: a GOAL_BASIN's trail end is measured from where the basin is drawn. That point is `trail.BASIN_SCREEN`, s55-t54's basin calibration map, and the cut stays `IN_GOAL_PX` 45. Goal rails and pads keep `screen_position`. Evidence: the basin's floor centroid is 1.4-2.4 px from this map on three boards and 20.4-22.5 px from the ring map. 53BGHGUWAD's three runs went from 45.6-46.1 px (a miss) to 23.3-23.8 px (finished). Across 244 labelled runs no label changed, and verified basin ends went from 7.5-42.1 px to 5.0-27.1 px. It amends D117's reader rows (s55: *pads and goals on stackers are read at their raised screen point*).
  - `plan.md`, *Named, not fixed*:
    - (a) `scripts/score_trail_maps.PIECE_CENTRE` repeats `BASIN_SCREEN`'s numbers. Its *ring centroid* column now reads basins at the drawn point, so its docstring's "the reader as it ran before s56-t1" is stale.
    - (b) Five probe judges still read a basin at the ring point, because they call `trail.read` directly without `basins=`: `rail_board`, `rail_landings`, `height_pieces`, `probe_rail_limit` and `probe_threeway_rail`. Each needs `basins=layout.basins`, or its own list from its manifest for `height_pieces`.
    - (c) `layout_and_hidden`'s hidden-goal test and `goals_under_level` place a basin at the ring point.
  - `observations.md` candidate: a goal point that is off by a fixed amount, under a fixed radius, shows only where the offset and the marble's place add up. Before this, the widest basin finish already sat at 42.1 of 45 px (`D3B6WBRLSQ`), a 3 px margin, and no check reported it. A cheap always-on signal would be the scorer printing the widest verified end per goal kind beside the cut.
- **Friction:**
  - The open's "216 labelled runs" did not match: `score_trail_maps.labelled_runs()` yields 244 today, and `eval_hidden_miss --all` reads its 142 (s57) subset. Both were scored.
  - A scratch scorer run from the scratchpad imported the worktree's `traxgen` through the venv's editable install, not the `git archive` copy in its working directory, because a script's own folder comes first on `sys.path`. The before run was still valid: trail.py was unedited when its workers started. The after run puts the working directory first. `python -m` from the archive's root is unaffected.
  - The Mac's load average was 49-74 during the scoring, with the emulator probe and other worktrees' suites running.
- **Next:** a fresh reviewer and the main session's check before merge (a grader change). Then the three *Named, not fixed* items, (b) first, since probe judges on basin boards read through the old point.
