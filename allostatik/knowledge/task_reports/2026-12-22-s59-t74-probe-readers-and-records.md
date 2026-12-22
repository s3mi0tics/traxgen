# s59-t74 — three probe tools read and record as the rest of the harness does

**Status:** DONE

**In one paragraph:** Three harness scripts now call what the harness already has. `height_pieces --judge` reads a board with a level through `trail.read_run`. Its 13 level boards now read `unread`, because each goal is drawn under the raised route. Before, the three labelled misses read finished. Its four boards with no level print the same lines as before. `finish_record` retries through `probe_finish_frames.two_tries`, so a failed try stays in the record with its error's type and notes, and the exception reaches the evidence file's header. `measure_goal_points` measures each trail end from the point the reader used, so a basin end is measured from where the basin is drawn. No grader code changed. The new tests pass under main's reader and under branch s59-t68's reader.

## Open (written before the work)

- **Goal:** Three small harness defects named by the audit of 2026-12-22 (rows 2, 3, 4). (a) scripts/height_pieces.py --judge reads a run with pads and goals only, with no relays, drop pieces or hidden-goal test, so on its level boards it calls labelled misses finished (s59-t46). (b) scripts/finish_record.py keeps its own two-tries loop: a bare error string, no notes, no failed_attempts, and keep_evidence gets no exception, so its evidence files lack the error lines boot_cause reads. (c) scripts/measure_goal_points.py measures every goal's trail end from trail.screen_point, so a GOAL_BASIN is measured from the ring point and not from where the basin is drawn. Fix each by calling what the harness already has; change no grader code.
- **Scope:** `scripts/height_pieces.py`, `tests/test_height_pieces.py`, `scripts/finish_record.py`, `tests/test_finish_record.py`, `scripts/measure_goal_points.py`, `tests/test_measure_goal_points.py`
- **Budget:** 90 minutes; saved frames only; no emulator, no uploads, no network; one niced process at a time
- **Done check:**
  1. *Step:* change only the three scripts and their three test files: height_pieces --judge builds its reading from the course the way scripts/deliver.py and the probe judges do (relays, drop pieces, the hidden-goal test), finish_record retries and records a failed try the way the shared render path does (failed_attempts with the error's type, notes, the exception handed to keep_evidence), measure_goal_points measures a basin from the point the reader uses for a basin
  2. *True after:* a drawn run on a level board whose only trail ends in a drop piece's column reads no finished verdict from height_pieces --judge; a fake render that fails once and then plays leaves one failed_attempts entry carrying the error's type in finish_record's record, and keep_evidence received the exception; a basin end drawn at the basin's own point measures an offset near 0 in measure_goal_points; every verdict height_pieces --judge gave on its saved non-level boards is unchanged
  3. *Miss cases:* a test that pins main's trail reader where branch s59-t68's reader differs (that branch is waiting to merge: write the tests so they hold under both, and say in the report how you checked); traxgen/trail.py or traxgen/android.py edited to make a script's job easier; height_pieces' judge output changed on a board with no level; a retry count or a sleep changed in finish_record; a saved record under screenshots/ rewritten
  4. *Reads:* the three scripts and their tests; how scripts/deliver.py, scripts/probe_step_turned.py and scripts/render_course.py build a reading and record a failed try; traxgen/trail.py's public names (read, not changed); s59-t46's report for the level boards; the saved runs under screenshots/ that height_pieces judges (read-only)
  5. *Check:* the new tests pass with -n 0; uv run python -m scripts.affected_tests --run passes; height_pieces --judge output on its saved boards diffed before and after, every changed line explained in the report; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run

## Close

- **What happened:**

  Words used below. The *reader* is `traxgen/trail.py`, which decides from a run's frames whether the marble finished. A *level* is a see-through raised plate. A *drop piece* is a DROP, SPIRAL or THREE_ENTRANCE_FUNNEL on a level. It drops the marble out of sight into the CATCH below it. The drop piece's *column* is the strip of screen the piece stands on (`trail.drop_column`). The reader takes a trail that ends within 31.2 px of the column (`trail.HANDOFF_PX`) as handed to the CATCH. A goal is *hidden* when it is drawn under the raised part of the route.

  1. **(a) `height_pieces --judge`.** `judge_run` now has two readings. A course with a level goes to `trail.read_run` with every saved frame, as `deliver.judge` and `probe_step_turned.read_one` do. The reader makes the CATCH a second starting point, hands on a trail that ends in the drop piece's column, and gives no verdict where the goal is hidden. A course with no level keeps the old reading, by launch pads and basins alone. The done check asks for that split. The reader also refuses the two `catch_*` boards ("a CATCH under no drop piece"), so those two have no other reading. `judge_run` now returns the verdict and the words to print. `None` means "no trail" on a board with no level and "unread" on a level board, so the word is chosen where the reading is made.
  2. **(b) `finish_record`.** The two-tries loop moved out of `main` into `render_entry(ctx, label, entry, render=render_one)`, so a test can hand it a fake render. `render_entry` calls `probe_finish_frames.two_tries`, the helper that `deliver.play_in_one_boot` uses. The try count stays at two. No wait was added or changed. The reason text handed to `keep_evidence` reads as before, `<label> attempt <n>: <Type>: <message>`.
  3. **(c) `measure_goal_points`.** `collect` takes each goal's point from `layout.goal_point(e.goal)`, the point the reader measured the trail end from. Before, it took `trail.screen_point` for every kind of goal.
  4. **Order.** Each part is two commits, the failing test and then the fix.
  5. **How both readers were checked.** Branch s59-t68 changes `traxgen/trail.py`, `tests/test_trail.py`, `tests/test_probe_twins.py`, two reports and one doc, and nothing else (measured, `git diff --stat` from the merge base). So this branch with s59-t68's `trail.py` copied in is what a merge of both gives for this task's six files. I exported this branch at e23a993 with `git archive` into the scratchpad and copied in `traxgen/trail.py` from s59-t68 at d8f0147. I ran the three test files and the judge in that folder. A script run there printed `traxgen/trail.py`'s path and whether the module holds `ON_DROP_PX`, a name only s59-t68's reader has. It printed the scratch path and `True`. Neither worktree's `trail.py` was edited.

- **What changed:**
  - `scripts/height_pieces.py`: `judge_run`, and the two lines of `main` that print its result.
  - `scripts/finish_record.py`: the new `render_entry`, which `main` calls.
  - `scripts/measure_goal_points.py`: one line of `collect`, one line it no longer needs, and `GoalEnd`'s docstring.
  - `tests/test_height_pieces.py`: the basin test now runs on the two kinds of board with no level, and one new test draws a level board's bounced trail.
  - `tests/test_finish_record.py`: one new test.
  - `tests/test_measure_goal_points.py`: one new test.
  - This report.
  - Commits on branch `s59-t74`: 0c034e1 and 56c2c2c for (a), 05bf4ee and e5ceb82 for (b), ed4114e and e23a993 for (c), and the commit that adds this close.

- **Evidence:** every figure here is measured, from the commands named.
  - **Tests, `-n 0`:** `tests/test_height_pieces.py` 57 passed. `tests/test_finish_record.py` 9 passed. `tests/test_measure_goal_points.py` 8 passed.
  - **The same three files under s59-t68's reader:** 74 passed.
  - **`affected_tests --run`** (17 test files, run with `PYTEST_ADDOPTS="-n 0"`): `741 passed in 275.65s`. junit: tests 741, failures 0, errors 0, skipped 0.
  - **Each new test failed before its fix, with the predicted disagreement.**
    - (a) `assert True is None`, with the judge's words `placement None, 21.1px from (-2, 3)`. The old judge called the bounced trail finished.
    - (b) `assert [] == [(1, 'AdbCommandFailedError', ['the app was not in front'], '/evidence/1.txt')]`. A scratch run of the old loop showed that `keep_evidence` got `None` for the error. The record kept a top-level `evidence` path and nothing else of the failed try.
    - (c) `assert 24.150548648012187 < 4.0`. That is the offset of a trail end drawn at the basin's own point.
  - **(a) `height_pieces --judge` on its 17 saved boards, before and after.** `diff` shows 13 changed lines, the 13 level boards. The four lines for boards with no level are byte-identical: `catch_side5_from_raised_curve` finished at 11.9 px, `catch_side3_from_raised_curve` not finished at 50.8 px, `cannon_rail_up6_len3` finished at 17.9 px, `cannon_rail_up0_len2` finished at 15.0 px.

    ```
    1,7c1,7
    < drop_side2_adjacent NNWMTSWNJV: finished (placement active, 16.2px from (-3, 5)); declared any
    < drop_side2_rail ZIA4EWLDNG: finished (placement active, 39.0px from (-2, 3)); declared finished
    < spiral_side2_adjacent E8ZP22PJBI: finished (placement active, 17.4px from (-3, 5)); declared any
    < spiral_side5_rail EPDEPL3OVW: finished (placement active, 36.2px from (-2, 3)); declared finished
    < three_entrance_funnel_side2_adjacent HXWKNEYZMK: finished (placement active, 11.7px from (-3, 5)); declared any
    < three_entrance_funnel_side4_adjacent 7JOAGFVDRQ: finished (placement active, 11.7px from (-3, 5)); declared any
    < three_entrance_funnel_side0_rail OCZBOT8AJ9: finished (placement active, 42.5px from (-2, 3)); declared finished
    ---
    > drop_side2_adjacent NNWMTSWNJV: unread (placement active, goal (-3, 5) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 trails end in a drop piece and no trail leaves its CATCH); pad -3,3 16.2px from (-3, 5)); declared any
    > drop_side2_rail ZIA4EWLDNG: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end in a goal); pad -4,4 39.0px from (-2, 3)); declared finished
    > spiral_side2_adjacent E8ZP22PJBI: unread (placement active, goal (-3, 5) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 trails end in a drop piece and no trail leaves its CATCH); pad -3,3 17.4px from (-3, 5)); declared any
    > spiral_side5_rail EPDEPL3OVW: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end in a goal); pad -4,4 36.2px from (-2, 3)); declared finished
    > three_entrance_funnel_side2_adjacent HXWKNEYZMK: unread (placement active, goal (-3, 5) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end outside a goal); pad -3,3 46.2px from (-3, 5)); declared any
    > three_entrance_funnel_side4_adjacent 7JOAGFVDRQ: unread (placement active, goal (-3, 5) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end outside a goal); pad -3,3 45.1px from (-3, 5)); declared any
    > three_entrance_funnel_side0_rail OCZBOT8AJ9: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end in a goal); pad -4,4 42.5px from (-2, 3)); declared finished
    12,17c12,17
    < drop_side2_rail_fall1 M3Y4W7F5R4: not finished (placement active, 48.6px from (-2, 3)); declared finished
    < spiral_side5_rail_fall1 KYDMT9PMV7: finished (placement active, 41.9px from (-2, 3)); declared finished
    < three_entrance_funnel_side0_rail_fall1 9BSC9K42AV: finished (placement active, 44.1px from (-2, 3)); declared finished
    < drop_side2_rail_fall2 UMD6UMFA78: not finished (placement active, 48.6px from (-2, 3)); declared finished
    < spiral_side5_rail_fall2 8SFIY9OLFT: finished (placement active, 44.4px from (-2, 3)); declared finished
    < three_entrance_funnel_side0_rail_fall2 E9DENXBUH4: not finished (placement active, 45.7px from (-2, 3)); declared finished
    ---
    > drop_side2_rail_fall1 M3Y4W7F5R4: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end outside a goal); pad -4,4 158.2px from (-2, 3)); declared finished
    > spiral_side5_rail_fall1 KYDMT9PMV7: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end in a goal); pad -4,4 41.9px from (-2, 3)); declared finished
    > three_entrance_funnel_side0_rail_fall1 9BSC9K42AV: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end in a goal); pad -4,4 44.1px from (-2, 3)); declared finished
    > drop_side2_rail_fall2 UMD6UMFA78: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end outside a goal); pad -4,4 160.0px from (-2, 3)); declared finished
    > spiral_side5_rail_fall2 8SFIY9OLFT: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end in a goal); pad -4,4 44.4px from (-2, 3)); declared finished
    > three_entrance_funnel_side0_rail_fall2 E9DENXBUH4: unread (placement active, goal (-2, 3) is drawn under the raised part of the route, so the last frame cannot tell (it read: 1 of 1 trails end outside a goal); pad -4,4 45.7px from (-2, 3)); declared finished
    ```

    On every one of the 13 lines the word is now `unread`, because the reader finds the goal hidden. The words in brackets after `it read:` are what the last frame alone shows. They decide nothing on a board whose goal is hidden. Each trail end now carries the name of the piece its trail starts from.

    Line by line. The end pixels come from a scratch script that reads each run both ways.
    - `drop_side2_adjacent`, `spiral_side2_adjacent` (labelled finished): the same end pixel as before, 16.2 and 17.4 px from the basin. The end lies 13.8 and 14.9 px from the drop piece's column, so the reader hands the trail on, and no trail leaves the CATCH.
    - `drop_side2_rail`, `spiral_side5_rail`, `three_entrance_funnel_side0_rail` (the three labelled misses): the same end pixel as before, 39.0, 36.2 and 42.5 px from the basin. These were the false finishes. The last frame still reads "in a goal", because each end lies 42.6 to 49.5 px from the column, outside the 31.2 px hand-off. The hidden-goal test is what withholds the verdict.
    - `three_entrance_funnel_side2_adjacent`, `three_entrance_funnel_side4_adjacent` (labelled finished): the distance moved from 11.7 px to 46.2 and 45.1 px. The old end, (1614, 353), lies 19.0 px from the column. The reader's rule for a pad's trail joined to the CATCH's trail (s55-t70) then reads the trail from its other end, (1557, 356) and (1558, 355).
    - `drop_side2_rail_fall1`, `drop_side2_rail_fall2` (labelled finished): the distance moved from 48.6 px to 158.2 and 160.0 px. The old end, (1469, 477), lies 28.5 px from the column. The same rule reads the trail from its other end, 44.3 and 43.6 px from the pad.
    - `spiral_side5_rail_fall1`, `three_entrance_funnel_side0_rail_fall1`, `spiral_side5_rail_fall2`, `three_entrance_funnel_side0_rail_fall2` (labelled finished): the same end pixel as before, 41.9, 44.1, 44.4 and 45.7 px from the basin. Each lies 33.4 to 37.9 px from the column, so it is judged where it ends.

    That the s55-t70 rule moved the four ends is inferred. Its three conditions are each measured true on those four boards: the old end within 31.2 px of the column, the other end more than 31.2 px from the pad and from the CATCH, and no trail that the CATCH owns.
  - **(a) under s59-t68's reader:** all 17 words are the same. Two lines differ in one name. On `drop_side2_adjacent` and `spiral_side2_adjacent` the trail is named `catch -3,4` where main's reader names it `pad -3,3`. Distances are the same.
  - **(b) the record after the fix,** from the same scratch run: `keep_evidence` got the exception. The record holds `attempt: 2`, the render's fields, and one `failed_attempts` entry with `attempt`, `type`, `message`, `notes`, `command`, `returncode`, `stderr` and `evidence`.
  - **(c) on saved runs,** under the reader's own map (`RING_CENTROID`): on 18 saved labelled runs with 22 goal ends, I compared each offset's length with the reader's own distance for that end. Before the fix all 15 basin ends differed and the 7 goal-rail ends agreed. After the fix all 22 agree.
  - **(c) what can change in the script's output.** Over the 468 readable labelled runs on disk (514 goals, course files only): under `PIECE_CENTRE`, the map `collect` uses by default, no goal's point moved by more than 1.4e-12 px. Under `RING_CENTROID` the 181 basin points moved 9.4 to 24.5 px and the 333 goal-rail points did not move. So only the row "ring centroid, one point per cell" can change. I did not run the whole script.
  - **Lint and types:** `ruff check` passes on the six files. `mypy`, run on the six by module name, reports no error on a line this task changed. It reports 10 older errors: 7 in `scripts/height_pieces.py` and `scripts/measure_goal_points.py`, 2 in `tests/test_finish_record.py` and 1 in `tests/test_measure_goal_points.py`.
  - **Saved records:** `find -L screenshots -newer` the first run's output file lists no file, so nothing under `screenshots/` was written.
  - **Files changed:** `git diff --name-only 6db91c3 HEAD` lists the six files in scope, the ledger, and the s59-t75 and s59-t76 open reports that main added before the branch was cut. `traxgen/trail.py` and `traxgen/android.py` are not in the list.
  - **`task_check`:** `s59-t74: in scope -- 10 files changed since open commit 6db91c3, all declared`.

- **Decisions made inside the task:**
  - A board is a level board when its course holds a LARGE_LAYER or SMALL_LAYER (`trail.LEVEL_RADIUS`), so the saved `.course` file decides and not the test's name.
  - A board with no level keeps the pads-and-basins reading even where `read_run` could read it (the two cannon boards), so no line for such a board can change.
  - `judge_run` returns the words with the verdict, and `main` no longer picks the word.
  - A level board's `None` prints as `unread`, the word `probe_pillar_curve` and `probe_spiral_height` print.
  - A level board's line names the piece each trail starts from, because such a board can have two trails.
  - The level reading passes every saved frame to `read_run`, as the newer judges do.
  - `render_entry` hands the label to `two_tries`, not the share code, so the evidence reason reads as before and `control_first` and `control_last` stay apart.
  - The fake render reaches `render_entry` as a parameter, so the test patches nothing in `finish_record`.
  - The (b) test replaces `probe_finish_frames.keep_evidence`, as `tests/test_probe_finish_frames.py` does, so no test can write under `screenshots/device_evidence`.
  - The (c) test replaces `measure_goal_points._use_map` with the reader as loaded. The real `use_map` reloads `traxgen.trail`, and `collect` then sets `IN_GOAL_PX` to infinity for every test that runs later in the same process.
  - I did not run the whole of `measure_goal_points`. It reads 488 runs under two maps, and s59-t46 stopped it after 84 minutes of CPU time.
  - I did not add the burst to the level boards' lines. The done check does not ask for it.
  - The wider test run used `PYTEST_ADDOPTS="-n 0"`. `affected_tests --run` runs pytest with the project's default of one worker per core, and the Mac was on battery.

- **For the record:**
  - `plan.md`, *Named, not fixed*: s59-t46's two items are done (s59-t74). `height_pieces --judge` reads its level boards through `trail.read_run`, and `measure_goal_points` measures a goal from `TrailLayout.goal_point`.
  - `plan.md`, *Named, not fixed*, new: `height_pieces --judge` gives no verdict on any of its 13 level boards, because each goal is hidden. Its two `catch_*` verdicts still come from pads and basins alone, on boards the reader refuses because the trail curls (s55-t26). Do not read those two as findings.
  - `plan.md`, *Named, not fixed*, new: `score_trail_maps.use_map` reloads `traxgen.trail`, and `measure_goal_points.collect` leaves `IN_GOAL_PX` at infinity. A test that calls either one changes the reader for every later test in the same process. No test did before this task, and this task's test steps around it.
  - `plan.md`, *Named, not fixed*, new: `trail.read_run`'s docstring says that on the 13 height boards 8 of 10 finishes end outside the goal (s57-t21). Today's last-frame readings of those 10 are 5 outside a goal, 3 in a goal and 2 handed on with no CATCH trail (measured, from the judge's output above). That the docstring's count went stale when s59-t41 moved the basin point is a guess.
  - `environment.md`, s59 tools: `finish_record`'s `results.json` entries now carry `failed_attempts`, and `notes` when both tries fail. A record whose second try played no longer has a top-level `evidence` key. Files written before s59-t74 keep the old shape. No other script names `screenshots/finish_record` (measured, `grep`), so nothing reads those keys.
  - When s59-t68 merges, two `height_pieces --judge` lines will name a trail `catch -3,4` where they name it `pad -3,3` now. No verdict changes.

- **Friction:**
  - The pstack playbook wants a todo list beside the work. `task_check` counts untracked files, so the list went in the scratchpad.
  - The kickoff says one process at a time and also gives `affected_tests --run`, which starts a worker per core. I set `PYTEST_ADDOPTS="-n 0"`.
  - Time used: about 30 minutes of the 90, by the clock (08:00 to 08:31).
  - The done check says "level board" and "non-level board". The script had that word only on its `Test` class, not for a parsed course. I took a course's layers as the test.

- **Next:** a fresh reviewer on the diff, which is small. Then Colby's call on two things this task left as they were: whether the two `catch_*` boards should read `unread` too, and whether the level boards' lines should print the burst beside the reading, as the newer judges do.
