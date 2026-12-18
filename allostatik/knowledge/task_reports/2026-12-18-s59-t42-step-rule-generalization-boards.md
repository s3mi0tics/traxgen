# s59-t42 — boards for the step shapes the rule reaches but no board played

**Status:** DONE

**In one paragraph:** s59-t38's step rule reads 80 sampled search courses. Each one holds exactly one launch pad standing above the piece beside one of its ports. 33 of the 80 have a shape a played board had; 47 do not. `scripts.plan_unknowns` now prints every such shape (the lower piece, its side open or closed, the pad's height) with its count and the board tests that hold it. Eight new test boards cover 33 of the 47: a closed SWITCH_RIGHT 2 and 5 up, a closed CURVE 2 up, a closed GOAL_BASIN and GOAL_RAIL 5 up, an open THREEWAY 2 up, an open CROSS 5 up and an open CURVE 5 up. Each test has a control that differs in one height. All 16 are uploaded. `scripts/night_plans/s59-generalize.json` plays them in two rounds, about 20 minutes, each test declared by what the rule predicts: a closed side plays with one trail to the route's goal, an open side gets a pale play button. Nothing has played yet.

## Open (written before the work)

- **Goal:** s59-t38's step rule (on its branch, for Colby's yes) moves 80 sampled search courses; 33 match a played board, 25 use a played piece at a height no board used, 22 a lower piece no board used (SWITCH, THREEWAY, CROSS). Build, upload and plan the boards that test those: at least an open THREEWAY, an open CROSS and a closed SWITCH below a pad 2 up, plus the heights the 25 need most, each with its control at one height, declared outcomes written first, as a night plan.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes; uploads of the boards allowed; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* from s59-t38's sampled moves (run its rule's what-if, `plan_unknowns`' step forms with side and height), list the untested (piece, side open/closed, height) shapes by count; build one board per top shape, at most 8 test boards, each with a control; upload; write `scripts/night_plans/s59-generalize.json`; dry-run it.
  2. *True after:* the plan covers the three named piece shapes and the heights that cover most of the 25; each round's declared outcomes name what the rule predicts (closed: plays, one trail to the route's goal; open: pale button) and what a contrary reading would mean; the dry run fits in about 30 minutes.
  3. *Miss cases:* a board that differs from its control in more than the one height; a shape picked without its count; declared outcomes written after a play.
  4. *Reads:* s59-t38's report and branch (`git -C` the main repo `show s59-t38:...` for its code), s59-t32's boards and judge, today's judge outputs.
  5. *Check:* affected tests pass with `-n 1`; the shapes table (shape, count of the 47, board codes) in the doc; the dry-run schedule quoted.

## Close

- **What happened:**
  - Ran the search sample (every 997th of 4,654,469 courses: 4,668). 80 read UNMEASURED: 65 on a step, 15 on a second marble at a switch.
  - Added `pad_steps` to `plan_unknowns`. It spies on the checker's walk at launch, then reads each of the pad's ports the way the walk does (`_across`, `_unmeasured_step`): a lower piece beside the port, no rail, not the CATCH step. Each such step is classified by whether the lower piece's side to the pad takes a marble in. No code was copied from s59-t38.
  - Every one of the 80 holds exactly one pad step, and every lower piece stands at 0. The split reproduces s59-t38's: 33 played shapes, 25 a played piece at another height, 22 a piece no board used. The 15 switch shapes are the 15 second-marble courses.
  - Generalized `open_curve` into `open_beside` (any piece of fixed tracks); the two played open-curve courses still build to their pinned sha256.
  - Built two boards, `generalize-closed` (5 tests) and `generalize-open` (3 tests), each test with its control. Checked them under s59-t38's rule, its `track_graph.py` copied over today's package in the scratchpad: the 5 closed tests and every control read VALID, the 3 open tests INVALID. So each declared outcome is the rule's own prediction.
  - Pinned, uploaded with `plan_unknowns --upload`, pinned the codes, wrote the plan from the boards, dry-ran it.
  - Wrote the doc's new section: the rule in plain words, the 16 untested shapes with counts and codes, how the 8 were picked, what each outcome teaches.
- **What changed:** `scripts/plan_unknowns.py` (`Shape`, `pad_steps`, `shape_of`, the tally's `pads` and `pad_courses`, `pad_step_report` at the end of the ranking, `board_shapes`, `TRACKS`, `open_beside` in place of `open_curve`, the two boards, `PALE` and `REFUSED` moved up so the boards can declare them, the `SIDE_BY_SIDE` plan); `tests/test_plan_unknowns.py` (pad steps of each board, every port read, one test per shape and only new shapes on the new boards, the report's lines, the tally's pads, the new boards in the one-height check, the new plan file); `scripts/night_plans/s59-generalize.json` (new); `allostatik/knowledge/docs/s60-unknowns.md` (*How far the step rule reaches (s59-t42)*, the run command).
- **Evidence:**
  - `s59-t42: in scope -- 4 files changed since open commit 79beb98, all declared`
  - Affected tests (`scripts.affected_tests --base 79beb98`: 4 files), `-n 1`: 230 passed in 175.62 s.
  - `uv run python -m scripts.plan_unknowns`: `search: 4654469 courses at deliver's widest depth, every 997th checked: 4668; {'VALID': 4574, 'INVALID': 14, 'UNMEASURED': 80}` and `pad steps in the sample's unmeasured courses: 80 courses hold one; by shape (80 in all)`; the shapes, with counts and boards, are the doc's table.
  - `plan_unknowns --boards`: all 34 courses `pinned: True` and `ready`; each new test `UNMEASURED (pieces side by side at heights N and 0: unmeasured); lifted VALID`, each new control `VALID`.
  - Codes: `generalize-closed` W7TBQ9GM7M/4G444Z94J7 (SWITCH_RIGHT closed 2), XI2C68LFDJ/SHOT5RLOQL (SWITCH_RIGHT closed 5), 6DYRBP6KTV/DEM2Q4L267 (CURVE closed 2), UI3EYKFXGP/GUUEOO84D2 (GOAL_BASIN closed 5), PNY899VFEK/XCVE4C5QA8 (GOAL_RAIL closed 5); `generalize-open` A4Y7IGZ9TA/JWQWV22CJQ (THREEWAY open 2), Z63IVUZ72I/JRQP4DCWIK (CROSS open 5), CCAUOMFJ2F/L69UZODEOX (CURVE open 5). Test first, control second.
  - Dry run: `round 1 generalize-closed at 14:20: ... 10 plays, no uploads; ~12 min`, `round 2 generalize-open at 14:32: ... 6 plays, no uploads; ~8 min`, `2 round(s) fit by estimate before 2026-12-18 23:59 (2 in the plan, run once); up to 0 of 750 uploads`.
- **Decisions made inside the task:**
  - A shape is the lower piece, whether its side to the pad takes a marble in, and how far up the pad stands above it. Sides are not part of the shape; within a shape, a test takes one side.
  - Classified by the checker's own walk rather than a copy of s59-t38's `_pad_step`, so the count holds on main and needs nothing merged.
  - The 8 tests are the 6 commonest untested shapes plus the commonest open THREEWAY and open CROSS shapes: 33 of the 47. The four tests of played pieces cover 19 of the 25 at heights 2 and 5; the closed GOAL_BASIN 7 up (3) lost to the closed SWITCH_RIGHT 5 up (4) on count.
  - The open CROSS is tested 5 up, not 2 up as the brief said: the sample holds it 5 up twice and 2 up once.
  - The closed CURVE, GOAL_BASIN and GOAL_RAIL tests use the side each piece shows most often across heights, which is the side its played board used, so each differs from that board only in height. The closed SWITCH_RIGHT uses side 3, 3 of its 6.
  - The open THREEWAY uses side 1: its two courses 2 up tie between sides 1 and 3, and side 1 is the commoner across heights.
  - The open CURVE 5 up uses side 2, as the played `UNFJB7TCKU`, not the sample's commonest side 4: that sharp turn would put the basin beside the pad as well, a second difference.
  - A closed control raises the lower piece to the pad's height (as step-closed); an open control lowers the pad to the plate (as step-open), because raising an open piece adds a second step, the piece above its goal.
  - Each test declares the rule's prediction (`FINISH_ROUTE` or `REFUSED`), not "any".
  - Two boards, one round each, so the night pays the round's fixed time twice, not eight times.
- **For the record:**
  - `plan.md` item 2, beside s59-t38: the step rule's reach is planned, not measured. `scripts/night_plans/s59-generalize.json` (16 plays, about 20 minutes) tests 8 shapes the played boards did not hold, covering 33 of the 47 sampled courses the rule reaches beyond them. Left with no board: GOAL_BASIN closed 7 up (3) and 4 up (2), SWITCH_LEFT closed 2 up (3), SWITCH_RIGHT open 5 up (2), THREEWAY open 5 up, CROSS open 2 up, CROSS closed 2 up, GOAL_RAIL closed 4 up (1 each).
  - The merge order with s59-t38: once its rule is on main, the 8 new tests read VALID or INVALID, not UNMEASURED, so its `Case.reads` must be set on them (closed: VALID, open: INVALID, the rule's reading) or `problems` and `test_tests_read_unmeasured_on_their_rule...` fail on them. Set them from the play, not before: a test the app contradicts is the rule's error, not the case's.
  - `decisions.md`, after the play: for each test the app agrees with, the rule's reach widens to that piece and height on evidence; any test it contradicts narrows the rule before s59-t38 merges.
- **Friction:**
  - The brief named "an open CROSS ... below a pad 2 up"; the counts by height came after it was written and favour 5 up. The task took the count, which the done check's miss case ("a shape picked without its count") asks for.
  - s59-t38's branch and this one both edit `plan_unknowns.py`, its test and the doc. The doc section sits away from s59-t38's hunks; `test_search_tally_checks_every_stride_th_course_only` is rewritten by both, so that merge needs a hand.
  - The scratch read under s59-t38's rule needed its `track_graph.py` over today's package, because main has changed `trail.py` since s59-t38's base; only `track_graph.py` differs in `traxgen/` between that base and the branch.
- **Next:** play `scripts/night_plans/s59-generalize.json` once the emulator is free (`caffeinate -di uv run python -m scripts.night --plan scripts/night_plans/s59-generalize.json --until 23:59`), then read `--judge generalize-closed` and `--judge generalize-open` against the declared outcomes. Then Colby's yes on s59-t38, with the merge note above.
