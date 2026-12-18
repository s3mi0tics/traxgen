# s59-t32 — follow-up boards from the day night: which step-downs the app refuses, and the left BERNOULLI again

**Status:** DONE

**In one paragraph:** The day night's step-down refusal covers fewer courses than s59-t16's page said. The planner now says which side of the lower piece faces the raised pad, and whether that side takes a marble in. Counted that way, 48 of the 65 sampled steps have a closed side to the pad, and only 3 have the open basin side the step-down board tested (all at 5 up; the board's own step2 shape has 0). Two new boards test the rest. step-closed holds three tests and their controls: a closed basin, CURVE and GOAL_RAIL side beside a raised pad. step-open holds an open CURVE side and its control. With step-down they cover 58 of the 65. All 8 courses are uploaded and pinned. `scripts/night_plans/s59-followup.json` plays them, then the left BERNOULLI and its control twice more; the dry run fits 3 rounds in about 18 minutes, no uploads. The judge now reads a pale play button as "refused", and reads every run of a code, so the 2-run replay is not lost.

## Open (written before the work)

- **Goal:** The day night (screenshots/night/20261218-120339) found: a launch pad 2 or 5 up beside a GOAL_BASIN at 0 makes the play button pale (the app refuses the layout), while a pad 4 up with a lower CURVE beside it whose facing side has no way in plays; and the left BERNOULLI rail falling 6 read a trail/burst disagreement. Build, upload and plan the boards that say how far the step-down refusal reaches across the search's step-down forms, plus a replay of the left BERNOULLI, as a night plan ready to run today.
- **Scope:** `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes; uploads allowed (boards only, through the script's existing upload path); no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* from `plan_unknowns`' step-down forms in the search sample, pick the forms that cover most of the 65 sampled courses beyond 'pad 2 up beside a basin'; build one test board per form with a control at one height; upload; add a plan `scripts/night_plans/s59-followup.json` with those rounds and a 2-run replay of `53BGHGUWAD` plus its control `KSI4JZPSIC`; record the declared outcomes, now including 'a pale play button says the app refuses the layout'.
  2. *True after:* each new board's code is in the plan and in the doc, with what each outcome teaches; the plan dry-runs under `scripts.night --plan ... --dry-run`; the step-down judge maps a pale button to its own reading instead of 'unread'.
  3. *Miss cases:* boards that test the same form twice; a board whose control differs from the test in more than the one height; a form picked by guess rather than from the sample's counts; a judge that still prints 'unread' for a pale button.
  4. *Reads:* `scripts/plan_unknowns.py` (its forms printout and `--judge`), round 4/5/7 judge outputs in `screenshots/night/20261218-120339/`, `traxgen/track_graph.py`'s `_unmeasured_step` (a CATCH 7 lower by side 5 or 3 is already a measured step, s55-t26).
  5. *Check:* affected tests pass with `-n 1`; the dry run's schedule quoted; the forms table (form, count of the 65, board code) in the doc.
- **Outcomes declared before any live run:** written into each board's `declared` and the plan (`scripts/night_plans/s59-followup.json`) before any play: each control finishes with one trail in its route's goal; each test is declared any, with a pale button read as "the app refuses the layout"; the BERNOULLI replay's control finishes on both new runs, and its left rail is read over its two new runs beside the day's.

## Close

- **What happened:**
  - Read the day night's judges: step2 `UZZS7P4JUP` and step5 `G8N55XYU7J` pale (placement inactive), the control `PKASEE5GTD` finished; rail-over, catch-rail and bernoulli_right finished; bernoulli_left `53BGHGUWAD` read a trail outside the basin and a glow-burst finish on 5 sparkles.
  - The forms printout grouped steps by kind and height only. A scratch read of the 65 showed the side mattered: every one of the 13 "STARTER 2 beside GOAL_BASIN 0" courses turns the basin's closed side to the pad. So `form_of` now names the side and whether it is open, and the ranking prints every step and two groupings.
  - The search sample, by the lower piece: basin closed 23, CURVE closed 13, GOAL_RAIL closed 11, CURVE open 8, THREEWAY open 3, basin open 3, CROSS open 3, CROSS closed 1. By the pad's height: 2 up 33, 5 up 26, 4 up 3, 7 up 3. Every sampled course has one STRAIGHT rail and no level.
  - Picked four tests, one per group, each the group's commonest exact form: basin closed side 3 at 2 up (7), CURVE closed side 1 at 5 up (4), GOAL_RAIL closed side 3 at 2 up (3), CURVE open side 2 at 2 up (2, tied with 5 up side 4). Built, checked (each test UNMEASURED on its step, VALID lifted; each control VALID; all pass `validate_strict` against Colby's set; the trail reader sees every goal), pinned and uploaded 8 of 8.
  - The judge printed "unread" for a pale button, and read only a code's newest run. A `runs: 2` replay writes `run_1` and `run_2` beside the day's run, so the judge now prints one line per run, oldest first.
- **What changed:** `scripts/plan_unknowns.py` (`Step`, `step_of`, `step_report`, the steps count in `SearchTally`, `closed_beside`, `open_curve`, boards `step-closed` and `step-open`, `Plan.boards` as a tuple, `runs_of`, `run_line`, the pale reading), `tests/test_plan_unknowns.py` (38 tests, was 21), `scripts/night_plans/s59-followup.json` (new), `allostatik/knowledge/docs/s60-unknowns.md` (the day's results, the corrected count, the follow-up boards), this report.
- **Evidence:**
  - `task_check`: `s59-t32: in scope -- 5 files changed since open commit 4e04b85, all declared`.
  - `affected_tests --base 4e04b85`: `tests/test_plan_unknowns.py`; `pytest -n 1 -q tests/test_plan_unknowns.py`: 38 passed.
  - One mutant, killed: the pale reading put back to "unread" fails `test_judge_reads_a_pale_play_button_as_refused_on_every_run`.
  - `ruff check` on both Python files: all checks passed.
  - `uv run python -m scripts.plan_unknowns`: the ranking as s59-t16 printed it (4,654,469 candidates, 4,668 checked, VALID 4,574, INVALID 14, UNMEASURED 80; rank 1 at 65), plus the step report quoted above.
  - Uploads, `plan_unknowns --upload`: basin_closed `FAMAHTUWHZ`, control `NDE5HB6N9V`; curve_closed `JEQ3HSZ7WB`, control `DYF6XKBKGB`; goal_rail_closed `MEQGF78C5P`, control `U5VXOOQ72S`; curve_open `UNFJB7TCKU`, control `8SQ8YRC5V6`.
  - Dry run, `scripts.night --plan scripts/night_plans/s59-followup.json --until 23:59 --dry-run`: step-closed 6 plays ~8 min, step-open 2 plays ~4 min, bernoulli-replay 4 plays ~6 min; `3 round(s) fit by estimate before 2026-12-18 23:59 ... up to 0 of 750 uploads`.
  - `--judge step-down` on the day's frames now prints `reads as: refused: a pale play button, the app refuses the layout` for both tests.
- **Decisions made inside the task:**
  - A step's form names the lower piece's side and whether its rule takes a marble in there. Kind and height alone hid the split that decides the boards.
  - Closed-side tests keep the closed piece off the route. The control then raises that one piece to the pad's height and nothing else moves. The route is the pad's STRAIGHT rail falling into a goal, a form that finished today (`KSI4JZPSIC`, `3RZDMBJI54`).
  - For the closed basin, the route ends in the GOAL_RAIL after a CURVE, because the set has one basin and the checker refuses a rail into a GOAL_RAIL.
  - The open-CURVE control lowers the pad to 0, as step0 did.
  - Four tests, not more: the fourth group (open CURVE, 8) splits "any open side is refused" from "some pieces only"; THREEWAY and CROSS (7 together) wait for its answer.
  - Two boards, two rounds: closed sides in one boot, the open side in another, so each round answers one question.
  - The judge reads every run of a code, oldest first, so a replay's runs are not dropped. The day's single-run boards print the same lines as before.
  - `Plan.board` became `Plan.boards`, a tuple, since one unknown now has three boards.
  - The trail-reader test allows more than one goal; two of the new boards have two goals, both in view.
- **For the record:**
  - **s59-t16's step-down shape was mislabelled.** "Pad 2 up beside a basin, 13 of 65" were all closed basin sides. The board tested an open side, 3 of 65 (all at 5 up). Its pale result is real but narrow.
  - **The day night's step-down result** (2026-12-18, `UZZS7P4JUP`, `G8N55XYU7J`): the app refuses a launch pad 2 or 5 up beside a GOAL_BASIN at 0 whose open side faces it. No rule written yet.
  - **rail-over** (`ZO4GOXNRB9`), **catch-rail** (`IWG9UZCJCF`) and **bernoulli_right** (`R4TEGL8DMT`) finished, each beside a finishing control; each is a one-run answer for its own task and Colby's yes.
  - **bernoulli_left** `53BGHGUWAD` disagrees with itself: trail outside the basin, burst finished by glow on 5 sparkles. Replayed in the follow-up plan.
  - The follow-up plan is `scripts/night_plans/s59-followup.json`; codes and what each outcome teaches are in `s60-unknowns.md`.
- **Friction:**
  - The brief and the done check both said "a CATCH 7 lower" for the measured step; `track_graph.CATCH_STEP_GAP` is 6. No effect on the boards.
  - The ranking takes about 8 minutes at load average 7 with a night running, against s59-t16's 270 s; the first run was stopped to add the side to the forms, then rerun once.
  - The scratchpad is shared with other agents; scratch files here carry a `t32_` prefix.
- **Next:**
  - Run `s59-followup.json` when the emulator is free (main session). Read with `--judge step-closed`, `--judge step-open`, `--judge bernoulli`.
  - If the closed sides play and the open CURVE is refused, the candidate rule is "a raised pad beside a lower open side is refused; a closed side is no connection". It would cover 58 of the 65, and a THREEWAY or CROSS open board would test its reach.
