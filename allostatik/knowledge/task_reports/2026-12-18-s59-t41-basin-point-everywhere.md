# s59-t41 — every reader places a basin where it is drawn (s59-t39's review, low findings)

**Status:** DONE

**In one paragraph:** One function in `traxgen/trail.py`, `piece_point(kind, cell, height)`, now says where the reader places a piece. A GOAL_BASIN goes where a basin is drawn (`BASIN_SCREEN`, raised `RAISE_PX` per small stacker). Every other piece goes at `screen_point`. The old `goal_point(cell, height, basin=)` is gone. The hidden-goal test, `goals_under_level`, `read`, `earlier_frames`, `race_result`'s lanes, `read_trail_ends`, `occlusion_census`'s goals, `probe_threeway_rail`'s judge and `probe_hidden_miss` all go through it. No verdict changed on today's saved runs, in any judge in scope, in `eval_hidden_miss --all`, or across the labelled runs. What moved: distances to basins (the threeway rail boards' seven ends: 17.5-36.6 px became 12.2-20.1 px), `read_trail_ends` now finds goals on the basin board at all, and `occlusion_census`'s table 2 measures the 13 hidden basins from the drawn point. In the search, 900 of 36,948 generated level routes ending in a basin stop being refused as hidden, because the drawn basin is clear of the raised route; none becomes hidden. Four probe judges outside this task's scope still read basins at the ring point (see For the record).

## Open (written before the work)

- **Goal:** Finish s59-t39's change everywhere a basin's screen point is read, per its reviewer: `trail.goals_under_level` and the hidden-goal test use `BASIN_SCREEN` (trail.py ~486-492, ~511); `scripts/race_result.py`, `scripts/read_trail_ends.py`, `scripts/occlusion_census.py` and the five probe judges s59-t39's report lists read basins the same way, through one shared function rather than copies; stale comments (`IN_GOAL_PX`'s 'GOAL_BASIN 26-32 px', the '20-23 px' offset that holds only near the E corner: 9.4-24.7 px across the board) say what was measured; the frames test stops reading every `run_N` folder (pin the three runs it was written from).
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `scripts/race_result.py`, `tests/test_race_result.py`, `scripts/read_trail_ends.py`, `tests/test_read_trail_ends.py`, `scripts/occlusion_census.py`, `tests/test_occlusion_census.py`, `scripts/probe_threeway_rail.py`, `scripts/probe_spiral_height.py`, `scripts/probe_pillar_curve.py`, `scripts/plan_unknowns.py`, `scripts/probe_hidden_miss.py`, `tests/test_probe_threeway_rail.py`, `tests/test_probe_spiral_height.py`, `tests/test_probe_pillar_curve.py`, `tests/test_plan_unknowns.py`, `tests/test_probe_hidden_miss.py`
- **Budget:** 90 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* one function gives a goal's screen point by kind; every reader above calls it; tests; re-run each probe judge on today's saved runs and `eval_hidden_miss --all` before and after.
  2. *True after:* every judge's verdicts on today's runs (night folders 20261218-120339 and 20261218-131709) are unchanged except where a basin point moves a reading, each such change listed; no labelled miss moves; `occlusion_census --no-search` output diffed and every change explained.
  3. *Miss cases:* a copy of BASIN_SCREEN in a second file; a probe judge left on the old point; a changed verdict not listed.
  4. *Reads:* s59-t39's report (its For the record) and its reviewer's four low findings (in this report's Close); `traxgen/trail.py`.
  5. *Check:* affected tests pass with `-n 1`; before/after outputs diffed and quoted.

## Close

- **The reviewer's four low findings on s59-t39, verbatim:**
  1. "The hidden-goal test and `goals_under_level` still place a basin at the old point (`traxgen/trail.py:486-492`, `:511`). I checked 36,948 generated level routes ending in a basin: none would become hidden at the new point. 900 are hidden only at the old point, which makes them refused or no-verdict, the safe direction. None of the 91 basin courses on disk changes either way."
  2. "Readers that still use the old point and are not named in the report: `scripts/race_result.py:291` (race routes can end in basins), `scripts/read_trail_ends.py:54` and `scripts/occlusion_census.py:139`. None of them feeds the labels deliver or the night hands out."
  3. "Tests: the synthetic test (`tests/test_trail.py:1114`) pins one cell, one direction and ground level only. It does not test a raised basin. The frames test (`:1143`) reads every `run_N` folder. Night probe rounds played these codes today, so a later replay changes what the test reads, and a real miss in a replay would fail the suite."
  4. "Stale comments: the `IN_GOAL_PX` note 'GOAL_BASIN 26-32 px' was measured from the old point. The '20-23 px' figure in the `BASIN_SCREEN` comment and the docstring holds only near the E corner; across the board the offset is 9.4-24.7 px."

- **What happened:**
  1. **One function.** `trail.piece_point(kind, cell, height=0)` replaces `goal_point(cell, height, *, basin)`. It is the only reader of `BASIN_SCREEN`. `TrailLayout.goal_point(cell)` applies it to a layout's goal: its kind from `basins`, its height from `heights`. Callers migrated, and the old function deleted, in this commit.
  2. **Finding 1.** `layout_and_hidden` now builds the layout first and tests `layout.goal_point(g)` against the raised route. `goals_under_level` reads each goal's kind from the course. The search sample, re-run on this code (`t41-levels.py`, 12 s): 73,896 routes walked, 36,948 level routes ending in a basin read; hidden at the old point only 900, at the new point only 0; under a level, 0 change either way. Those are the reviewer's numbers exactly.
  3. **Finding 2.** `race_result.lanes_for` places every lane piece with `piece_point`, so a lane into a basin ends at the drawn basin. `read_trail_ends._layout` now returns basins and counts them as goals: before, a `tests` manifest's GOAL_BASIN was no goal at all. `occlusion_census.Goal.point` uses `piece_point`. In scope too: `probe_threeway_rail`'s judge passes `basins=layout.basins` to `read`, and `probe_hidden_miss` measures its goal through `layout.goal_point`. `probe_spiral_height`, `probe_pillar_curve` and `plan_unknowns` judge through `read_run`, which already took the basin point from s59-t39, so they needed no edit.
  4. **Finding 3.** Two new tests in `tests/test_trail.py`: a raised basin (6 small stackers) and a basin that is hidden only at its ring-map point. The frames test now reads named run folders: 53BGHGUWAD's own folder, run_1, run_2; R4TEGL8DMT's own; KSI4JZPSIC's own, run_1, run_2.
  5. **Finding 4.** Both comments re-measured (see Evidence).
  6. **Before and after.** "Before" is da4f023 exported with `git archive` to the scratchpad and run with the worktree's venv from that folder; each run printed `traxgen/trail.py`'s path to confirm which code ran.

- **What changed:**
  - `traxgen/trail.py`: `piece_point` (replaces `goal_point`), `_goal_kind`, `TrailLayout.goal_point`; `read`, `earlier_frames`, `layout_and_hidden`'s hidden test and `goals_under_level` use them; the module docstring, `IN_GOAL_PX` and `BASIN_SCREEN` comments.
  - `scripts/race_result.py`, `scripts/read_trail_ends.py`, `scripts/occlusion_census.py`, `scripts/probe_threeway_rail.py`, `scripts/probe_hidden_miss.py`: on `piece_point` or `layout.goal_point`.
  - `tests/test_trail.py`: `_past_the_basin` (the t39 synthetic trail, by cell and height); `test_a_raised_basin_is_measured_from_where_it_is_drawn_raised`; `CLEAR_BASIN` and `test_a_basin_is_hidden_by_where_it_is_drawn_not_by_its_ring_map_point`; `BERNOULLI_RUNS` names its folders.
  - `tests/test_race_result.py`: `test_a_route_into_a_basin_is_judged_from_where_the_basin_is_drawn`.
  - `tests/test_read_trail_ends.py`: `test_a_basin_in_a_manifest_is_a_goal_read_where_it_is_drawn`.
  - This report.

- **Evidence:**
  - Affected tests (`scripts.affected_tests --base da4f023`, 70 files, `-n 1`): `1992 passed in 483.40s`; junit tests 1992, failures 0, errors 0, skipped 0, so the pinned frames test and the 9SJW2ZA42P test ran.
  - Tests changed after that run started, re-run: `tests/test_trail.py`, `tests/test_race_result.py`, `tests/test_read_trail_ends.py` with `-n 1`, `129 passed in 139.50s`.
  - The new race_result test fails with `lanes_for` put back on `screen_point` (patched in a one-off process). The `CLEAR_BASIN` route is refused by da4f023's code: `goal (-3, 4) is drawn under the raised part of the route`; this code reads it.
  - **Probe judges, before vs after** (`t41-judges.py`, every judge the two nights ran plus `probe_hidden_miss --judge` and `race_result` on both race manifests). Only `probe_threeway_rail --judge` changed, and only in distances; every verdict and "rule holds" stayed:
    - RODC9VKI8M run_1: control_beside 33.5 -> 20.1 px, into_side1 17.5 -> 17.7, into_side2 31.6 -> 18.7, into_side3 27.6 -> 12.2, into_side5 28.6 -> 19.2, out_of_side5 26.4 -> 20.0 px.
    - VNDQ7FUKNG run_1: out_of_side2 36.6 -> 20.0 px.
    - `probe_pillar_curve`, `probe_spiral_height`, `plan_unknowns` (step-down, rail-over, catch-rail, bernoulli, step-closed, step-open), `probe_hidden_miss` (no saved runs) and `race_result` (race.json's routes end in goal rails; race_search.json's end in basins but have no runs): identical.
    - The before judges were run twice, at the start and next to the after run: identical, so no new run folder entered between.
  - **`read_trail_ends` on the basin board** (6ZX7WEFRTJ, `goal_basin.json`): before, rot1, rot3 and rot5 read `goal None at None px  not in goal`; after, `goal (-4, 1) at 14.4 px`, `(-2, -3) at 14.6 px`, `(0, 3) at 14.4 px`, all IN GOAL. The burst says finished (89 sparkles). The same ends are 32.2, 31.2 and 26.4 px from the ring-map point.
  - **`eval_hidden_miss --all`**: before and after byte-identical, `today finished 114/13/0   missed 0/0/15   misses handed out 0   misses caught only by the rules 5`.
  - **Labelled runs** (t39's scorer, 260 runs today): before and after, verified 226 / unverified valid 18 / rejected 16 (all 16 misses); **labels changed 0, verdicts changed 0, reasons changed 0**, misses handed out none. `probe_hidden_miss`'s `geometry()` over its candidates hashes the same before and after.
  - **`occlusion_census --no-search`**: before and after run side by side on the same disk (273 runs; earlier pairs read 257 and 265 because the night was adding runs). Table 1 is identical: the same 24 hidden goals, hidden by the same things, the same reader verdicts and labels. Table 2 changes in its 13 GOAL_BASIN rows only, the height boards with a basin at (-3, 5) or (-2, 3), where the point moved 19.1 and 18.8 px up-left. The first trail head near the goal is now 0.4-5.4 px from the drawn point on the 10 finishes (was 4.0-17.0 px from the ring point), and 38.1-41.6 px on the 3 labelled misses (was 25.2-29.2 px). The summary line 'marble seen inside the circle before the last frame' goes 22 -> 21 of 24: three_entrance_funnel_side0_rail (a labelled miss, refused either way) had a marble sighting 39.1 px from the ring point and has none within 45 px of the drawn basin. The 11 goal-rail rows are unchanged. The census labels nothing; it is a measurement table.
  - **Comments re-measured:**
    - Offset between the two maps, over the standard square's 114 cells: 9.4 px at (7, -4) to 24.7 px at (-6, 4) (the reviewer's `review-t39-geom.py`).
    - `IN_GOAL_PX`'s basin figure: of the verified finishes among the 260 labelled runs, 56 trail ends at a basin lie 5.0-27.1 px from the drawn point (median 14.75, widest XJHO5WY5VJ). One more end, VH7HQDYHX7's at 97.3 px, is a trail handed to a CATCH, not judged. s52-t19's "26-32 px" are 6ZX7WEFRTJ's ends measured from the ring-map point (26.4-32.2 px); from the drawn point they are 14.4-14.6 px.
  - `task_check`: `s59-t41: in scope -- 10 files changed since open commit da4f023, all declared`

- **Decisions made inside the task:**
  - The function takes any `TileKind` and is named `piece_point`, not `goal_point`: `race_result`'s lanes map every piece through it, and a pad or rail named a goal would mislead.
  - `TrailLayout.goal_point(cell)` exists so `earlier_frames`, the hidden test and `probe_hidden_miss` ask the layout rather than each re-deriving kind and height. `read` keeps its sequence arguments, because four out-of-scope judges call it positionally.
  - The hidden test now places a basin at the drawn point, as the task's goal asked. Its effect is one-directional: 900 generated routes become readable, none becomes hidden. A trail end there is measured from that same point, so the test now asks about the point the reader uses.
  - `read_trail_ends`' rings path is unchanged: ring boards' goals are goal rails (s46-t3).
  - `RAISE_PX` stays on a raised basin, as s59-t39 decided; the new test pins it.

- **For the record:**
  - `decisions.md`, amending s59-t39's row: every reader places a GOAL_BASIN through `trail.piece_point` (BASIN_SCREEN, RAISE_PX per small stacker), the hidden-goal test and `goals_under_level` included. 900 of 36,948 generated level routes ending in a basin stop being refused as hidden; none starts. No verdict changed on today's runs or the 260 labelled runs.
  - `plan.md`, *Named, not fixed*:
    - (a) Four probe judges outside this task's scope still call `trail.read` without `basins=` and read basins at the ring point: `scripts/rail_board.py:194`, `scripts/rail_landings.py:196`, `scripts/height_pieces.py:287`, `scripts/probe_rail_limit.py:560`. Each needs `basins=layout.basins` (or, for `height_pieces`, its manifest's basins). This is the miss case "a probe judge left on the old point" for those four.
    - (b) `scripts/score_trail_maps.PIECE_CENTRE` still repeats `BASIN_SCREEN`'s numbers (s59-t39's (a)), with its own radius and raise; it is outside this scope. This is the miss case "a copy of BASIN_SCREEN in a second file".
    - (c) `scripts/measure_goal_points.py:197` measures goal ends from `trail.screen_point` for every goal kind.
  - `observations.md` candidate: a scope list written from a different source than the goal sentence. The goal named "the five probe judges s59-t39's report lists" (`rail_board`, `rail_landings`, `height_pieces`, `probe_rail_limit`, `probe_threeway_rail`), and the scope listed the judges the nights ran. Only `probe_threeway_rail` is in both.

- **Friction:**
  - The goal and the scope disagree on which probe judges are meant (For the record, last item). The task did the scope's list and named the four others rather than widening the `TASK-OPEN` line.
  - The night was live: `occlusion_census --no-search` read 257 runs before and 265 after, eight minutes apart, so its run count and pooled marble speed differed for reasons outside this change. Running before and after side by side on one disk removed that (Evidence). The labelled scorer read 260 runs both times.
  - Load average 11-14 during the runs, with the night's emulator up.

- **Next:** a fresh reviewer on the diff (a grader change, small), then the four out-of-scope judges in For the record (a), as one task that declares those four files and their tests.
