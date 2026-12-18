# s59-t44 — boards for the last step shapes no board played

**Status:** DONE

**In one paragraph:** s59-t42's shapes table left 8 shapes with no board: 14 of the 80 sampled search courses. A shape is the piece below the launch pad, whether its side to the pad is a wall or an opening, and how far up the pad stands. All 8 are buildable from Colby's set, so none was skipped. Two new boards hold one test each, and each test has a control that differs in one height. `remaining-closed` holds the walls: a basin 7 and 4 up, a left switch 2 up, a cross 2 up, a goal rail 4 up. `remaining-open` holds the openings: a right switch 5 up, a threeway 5 up, a cross 2 up. All 16 courses are uploaded. `scripts/night_plans/s59-remaining-steps.json` plays them in two rounds, about 20 minutes. Each test declares what s59-t38's rule predicts: a wall plays with one trail to the route's goal, an opening gets a pale play button. Nothing has played yet. With these boards, every shape in the sample has a board.

## Open (written before the work)

- **Goal:** s59-t42 left 8 step shapes (14 of the 80 sampled courses) with no board. Build, upload and plan one board per shape with its control, so the step rule on branch `s59-t43` rests on a play for every sampled shape. Declared outcomes from the rule, written before any play.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 75 minutes; board uploads allowed; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* take the 8 shapes from s59-t42's table ('8 shapes with no board'); build one test board and control each; upload; write `scripts/night_plans/s59-remaining-steps.json`; dry-run it.
  2. *True after:* 8 boards (or fewer, each skipped shape named with why: e.g. not buildable from Colby's set), each with its control and declared outcome; the dry run fits in about 25 minutes.
  3. *Miss cases:* a board differing from its control in more than one term; declared outcomes written after a play; a shape skipped without a reason.
  4. *Reads:* s59-t42's report and `plan_unknowns`' step forms printout; s59-t38's rule (branch `s59-t38` or `s59-t43`) for the predictions.
  5. *Check:* affected tests pass with `-n 1`; the shapes table (shape, count, codes) in the doc; the dry-run schedule quoted.
- **Outcomes declared before any live run:** each test's declared outcome is in its `Case` and in the plan file, written before any play: walls `FINISH_ROUTE`, openings `REFUSED`, closed controls `FINISH_ROUTE`, open controls `FINISH`.

## Close

- **What happened:**
  - Ran `plan_unknowns` (the search sample). Its pad-step table's 8 `no board` rows match s59-t42's list: basin wall 7 up (3), left switch wall 2 up (3), basin wall 4 up (2), right switch opening 5 up (2), cross wall 2 up, cross opening 2 up, threeway opening 5 up, goal rail wall 4 up (1 each).
  - The table does not say which side faces the pad, so a scratch script reran the sample and counted the sides of each shape from `pad_steps`.
  - Built every possible side of each of the 8 shapes in a scratch run. Each test read UNMEASURED on its one step and VALID when lifted. Each control read VALID. Each validated against Colby's set, and the trail reader saw one pad and its goal. So no shape had to be skipped.
  - A pad 7 up cannot use `closed_beside`'s 2-cell rail, whose limit is a fall of 5 (`RAIL_MAX_DROP`). `closed_beside` now takes the shortest rail whose limit carries the fall: 2 cells up to 5, 3 cells to 7. The 34 boards already pinned still build to their sha256.
  - Added the two boards, pinned the sha256s, uploaded with `plan_unknowns --upload`, then pinned the codes. A scratch script did both pins from the report, so no hash or code was typed by hand.
  - Read the 16 courses under s59-t38's rule (its `track_graph.py` loaded over the worktree's package, as s59-t42 did). The 5 wall tests and all 8 controls read VALID. The 3 opening tests read INVALID, `the app refuses the layout (s59-t38)`. So each declared outcome is the rule's own prediction.
  - Wrote the plan from the boards with a scratch script, so its probe lists and declared text equal the boards'. Dry-ran it.
  - Filled the 8 empty rows of the doc's shapes table with codes. Added *The last eight shapes (s59-t44)* and the run command.
- **What changed:** `scripts/plan_unknowns.py`: `closed_beside` picks its rail length from `RAIL_MAX_DROP`; the boards `remaining-closed` and `remaining-open`; the two boards added to `PLANS`. `tests/test_plan_unknowns.py`: the new plan file in `PLAN_FILES`, the new boards in the one-height check, and a test that the new boards hold exactly the 8 shapes. `scripts/night_plans/s59-remaining-steps.json` (new). `allostatik/knowledge/docs/s60-unknowns.md`.
- **Evidence:**
  - `s59-t44: in scope -- 4 files changed since open commit 63a8c61, all declared`
  - Affected tests (`scripts.affected_tests --base 63a8c61`: 4 files), `-n 1`: 251 passed in 173.84 s.
  - `ruff check scripts/plan_unknowns.py tests/test_plan_unknowns.py`: `All checks passed!`
  - `plan_unknowns --boards`: 50 of 50 courses `pinned: True`, `ready`, with a code.
  - Codes, test then control: `remaining-closed` K28BJ44OCN/5PV3FNLXPS (basin wall 7 up, side 3), KIQDVEVEX3/M4DALZOPY8 (left switch wall 2 up, side 1), 2QMB978F6H/HOTAD8ESTV (basin wall 4 up, side 3), GIV24FTLQL/YKCF66F7Z2 (cross wall 2 up, side 3), RV2467HHTB/J2RLKWCSBC (goal rail wall 4 up, side 3); `remaining-open` PIKFZA3HCV/7O7ATLT3EZ (right switch opening 5 up, side 4), PB58NQFKR8/6URVD2OP24 (threeway opening 5 up, side 1), IVT28AQ8HT/6IJBDX49OZ (cross opening 2 up, side 1).
  - Dry run: `round 1 remaining-closed at 14:54: ... 10 plays, no uploads; ~12 min`, `round 2 remaining-open at 15:06: ... 6 plays, no uploads; ~8 min`, `2 round(s) fit by estimate before 2026-12-18 23:59 (2 in the plan, run once); up to 0 of 750 uploads`.
- **Decisions made inside the task:**
  - Sides follow s59-t42's rule. Where a board already played the piece, the test takes that board's side, so the two differ only in the pad's height: basin 7 and 4 up side 3, goal rail 4 up side 3, threeway side 1, cross opening side 1. The sample's own sides differ for the goal rail (side 5, its one course), the cross opening (side 5, its one course) and the basin 4 up (sides 3 and 5, one each).
  - Where no board played the piece and side, the test takes the sample's side: the left switch side 1 (3 of 3), the cross wall side 3 (1 of 1).
  - The right switch's opening uses side 4, not side 0 (one course each). A marble entering side 0 stops against the lever, so its control could reach no goal and could not show the night worked.
  - The rail's length comes from `RAIL_MAX_DROP`, not from a new argument, so the builder cannot pick a rail the checker calls too steep.
  - Each control has its own upload, as in s59-t42. The threeway and cross opening controls match generalize-open's controls in layout (same side, pad on the plate) and differ only in title, so a replay of `JWQWV22CJQ` and `JRQP4DCWIK` would also have served.
  - Two boards, one round each, as s59-t42.
- **For the record:**
  - `plan.md` item 2, beside s59-t38: every shape in the search sample now has a board. `scripts/night_plans/s59-remaining-steps.json` (16 plays, about 20 minutes) tests the last 8, the 14 sampled courses no board held. Not played yet.
  - Merge order with s59-t43: once s59-t38's rule is on main, these 8 tests read VALID or INVALID, not UNMEASURED. Set their `Case.reads` from the play (walls VALID, openings INVALID where the app agrees), never from the rule. If s59-t43 lands before these boards play, `problems` and the case tests fail on these 8 until they do.
  - `decisions.md`, after the play: where the app agrees, the rule reaches pads 4 and 7 up, the left switch, the cross's wall, the right switch's opening, the threeway 5 up and the cross's opening 2 up on evidence. A contrary test narrows the rule before s59-t43 merges.
- **Friction:**
  - The pad-step table names each shape without its side, and a test must pick one. Counting the sides took a second 5-minute sample run. If a later task needs sides again, `pad_step_report` could print them.
  - A heredoc that edited the doc ran fine in this worktree's shell, though `environment.md` says agent worktrees refuse them.
- **Next:** play `scripts/night_plans/s59-remaining-steps.json` once the emulator is free (`caffeinate -di uv run python -m scripts.night --plan scripts/night_plans/s59-remaining-steps.json --until 23:59`), then read `--judge remaining-closed` and `--judge remaining-open` against the declared outcomes. Then set the 8 tests' `reads` on s59-t43 from that play.
