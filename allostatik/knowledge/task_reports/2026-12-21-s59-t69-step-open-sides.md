# s59-t69 — one played course for every open side below a raised pad that no play has held (boards, a plan and a reading; no checker or reader change)

**Status:** DONE

**In one paragraph:** The one-rail search holds 32 shapes of an open side below a raised launch pad (the lower piece, which of its own sides faces the pad, and the fall). 12 had been played. 18 of the other 20 now have one board each, and each was played twice on 2026-12-21: on all 36 runs the play button was white, the reader found one trail, and that trail was read ending in the goal (measured). On 32 runs no trail pixel lay on the step; on both runs of two boards the judge counted 9 and 7, under its mark of 20, and by eye those are the route's own trail where it passes through the lower piece. So on every open side played, the pad sent no marble down the step, as the narrowed rule on branch `s59-t67` reads it. 12 of the 18 boards are ones where a marble down the step would have visibly missed. Two shapes stay unplayed: a GOAL_BASIN with its side 2 to the pad, at both falls, 280 courses, which the camera cannot follow.

## Open (written before the work)

- **Goal:** The narrowed step rule (branch s59-t67) reads an open side below a launch pad as no connection for six kinds of lower piece at falls 2 and 5, but does not ask which of the piece's open sides faces the pad: 5,564 of the 14,868 one-rail search courses it turns valid show a side no play has held. Find every (lower piece, open side facing the pad, fall) the one-rail search holds, drop the ones already played, pick one search course for each of the rest where a marble that did step down would visibly miss, upload them, and write a night plan that plays each twice with a judge that reads every run by its trail. Then, after the main session plays the plan, read what it showed.
- **Scope:** `scripts/probe_step_sides.py`, `tests/test_probe_step_sides.py`, `scripts/night_plans/s59-step-sides.json`
- **Budget:** up to 24 uploads; one live plan of up to 48 plays, run by the main session on mains power; one agent; about 2 hours
- **Done check:**
  1. *Step:* a probe module that lists the open-side shapes of the one-rail search by (lower piece, its side facing the pad, fall) with how many search courses hold each and which were played, picks one course per unplayed shape, checks each offline, uploads the ones with no code yet, and judges played runs by trail; a night plan that plays each pick twice; after the plays, the report says what each run read
  2. *True after:* every unplayed shape has a pick with a share code in a manifest, or is named with the reason it has none; each pick is a course main's checker calls INVALID only for the open side below its pad; the plan dry-runs; after the plays the report holds one row per run, each naming its judge line, and one line per shape saying played as the rule says, refused, missed, or no result
  3. *Miss cases:* a pick whose goal or route is drawn close under a higher piece, so the reader cannot follow it (use s59-t66's 62 px guard); a pick where a marble stepping down would rejoin the route and finish anyway, counted as evidence (say for each pick whether a stepping marble would visibly miss, and prefer the ones where it would); shapes counted by kind and fall only; a shape reported played because another side of the same piece was; a finish claimed from the burst alone; a pale button read as a miss
  4. *Reads:* main's traxgen/track_graph.py for which courses hold an open side below a pad and by which side; the one-rail search as scripts/probe_step_sample.py walks it; screenshots/step_sample/manifest.json and scripts/plan_unknowns.py's boards for what was played; after the live run, the new night record's judge files, probe json and frames
  5. *Check:* the shape table printed by the module (shape, search courses in the stride, played or picked or none); the judge prints one line per run with the button, the trail's end against the goal, the number of trails, and the burst last; task_check says in scope; the new tests pass with -n 0
- **Outcomes declared before any live run:** (a) Expected for each pick: a white play button, and in both runs one trail read ending in the goal. Then the app plays that open side as the narrowed rule reads it: the pad sends no marble down the step. (b) A pale play button: the app refuses that layout. For that piece and side main's rule is right and the narrowed rule is wrong; the shape goes to Colby and must not read valid. (c) A trail seen ending outside a goal in clear view in both runs, or two trails from the one pad: a marble went down the step, or the route fails. The narrowed rule is wrong for that piece and side; the frames go to Colby. No rule is changed tonight. (d) The two runs of a pick differ: the lead reads the frames and counts trail pixels inside the goal's circle, plays it a third time, and says which reading the frames support. (f) A reading the judge cannot tell, or a play that did not load, is no result and is replayed once.

## First half: shapes counted, 18 boards built, uploaded and planned; nothing played yet (2026-12-21)

The task stays open. No emulator ran. Each claim is marked measured, inferred or guess.

- **The pass over the search (measured).** Stride 1: the whole one-rail search, 4,654,469 routes, in one niced process, 353 s. A route was built and checked only where its pad stands higher than a later tile beside it and the pad is not on a level; that built 153,618 courses. 70,904 hold a pad step: main reads 56,036 valid and refuses 14,868 for the open side. Those three counts equal s59-t64's, so the shortcut lost nothing. Each of the 14,868 holds exactly one open step and no closed one, is flat, passes the set check, and reads valid under the narrowed rule (branch `s59-t67` at `21d7128`, loaded from git). The script is scratch (`/private/tmp/claude-501/s/526551741206/scratchpad/t69/sample.py`); the module pins its counts.
- **What a shape is.** The lower piece, its own side turned to the pad, and the pad's fall onto it. The side is the piece's own: its rotation is taken off (`plan_unknowns.pad_steps`), so it is the same face however the piece is turned. A test turns a course to every angle it can stand at and gets the same shape.
- **The shapes (measured).** 32 shapes. The step sample played 12, the same 12 the lead listed (recomputed from the sample's course files). 20 are unplayed, in 9,144 courses. 18 have a pick. 2 have none.
- **A count that differs from the brief (measured).** Sides no play has held at any fall: CURVE 0 (784 courses), CURVE 3 (2,280), CURVE 4 (1,500), CROSS 1 (988), CROSS 5 (1,000), GOAL_BASIN 2 (280): 6,832 courses. The brief's 5,564 is CURVE 0, 3 and 4 with CROSS 5. It leaves out CROSS side 1 and GOAL_BASIN side 2.
- **The table (measured; `uv run python -m scripts.probe_step_sides` prints it).** "Would miss" is what main's track rules say of a marble that did go down the step (`read_as(course, steps_down=True)`).

  | Shape | Search courses | Played, or the pick's code | Course of the walk | A marble down the step |
  |---|---|---|---|---|
  | CROSS side 1, fall 2 | 494 | `GPLROZ27UV` | 2,078,518 | would visibly miss: leaves the CROSS into an empty cell |
  | CROSS side 1, fall 5 | 494 | `I29OYX5RKE` | 2,078,531 | would visibly miss: the same |
  | CROSS side 4, fall 2 | 476 | played, `DFSLMAX4OK` | | |
  | CROSS side 4, fall 5 | 476 | played, `CAWDCMAF2D` | | |
  | CROSS side 5, fall 2 | 500 | `S86A6Y4UXN` | 2,603,262 | would visibly miss: empty cell |
  | CROSS side 5, fall 5 | 500 | `OH8GFZERAZ` | 2,603,385 | would visibly miss: empty cell |
  | CURVE side 0, fall 2 | 392 | `9ELMUNEAA5` | 2,264,550 | would visibly miss: empty cell |
  | CURVE side 0, fall 5 | 392 | `EUEKX5L7ON` | 2,264,645 | would visibly miss: empty cell |
  | CURVE side 2, fall 2 | 1,230 | played, `FEUOKUC8CP` | | |
  | CURVE side 2, fall 5 | 1,230 | played, `PNDV98O5I7` | | |
  | CURVE side 3, fall 2 | 1,140 | `JCD62ILTZD` | 2,210,311 | would visibly miss: empty cell |
  | CURVE side 3, fall 5 | 1,140 | `9SZ588HU3I` | 2,210,322 | would visibly miss: empty cell |
  | CURVE side 4, fall 2 | 750 | `S7GG3ZPQ8Q` | 2,250,482 | would visibly miss: empty cell |
  | CURVE side 4, fall 5 | 750 | `AB64TRNL8O` | 2,250,587 | would visibly miss: empty cell |
  | GOAL_BASIN side 0, fall 2 | 143 | played, `K4J6Q3VABF` | | |
  | GOAL_BASIN side 0, fall 5 | 143 | `N3GRHPSJPJ` | 2,118,333 | would finish anyway: the lower piece is the goal |
  | GOAL_BASIN side 2, fall 2 | 140 | none | | all 140 draw the basin 48.9 to 57.7 px from the pad |
  | GOAL_BASIN side 2, fall 5 | 140 | none | | all 140 draw the basin 28.8 to 36.2 px from the pad |
  | GOAL_BASIN side 4, fall 2 | 145 | `7RXSDHZZP3` | 2,623,023 | would finish anyway: the lower piece is the goal |
  | GOAL_BASIN side 4, fall 5 | 145 | played, `K9ELPIWNHR` | | |
  | SWITCH_LEFT side 0, fall 2 | 250 | `UCHWHSATEH` | 2,021,513 | cannot tell by the rules: two marbles reach the switch |
  | SWITCH_LEFT side 0, fall 5 | 250 | played, `MOIAY6E52D` | | |
  | SWITCH_LEFT side 4, fall 2 | 130 | played, `RHU398QGP8` | | |
  | SWITCH_LEFT side 4, fall 5 | 130 | `SOQX76OBC6` | 2,603,388 | cannot tell by the rules; held in the switch (inferred) |
  | SWITCH_RIGHT side 0, fall 2 | 242 | `DA4FAK3GCU` | 1,864,894 | cannot tell by the rules; held in the switch (inferred) |
  | SWITCH_RIGHT side 0, fall 5 | 242 | played, `E2EM8FJWG4` | | |
  | SWITCH_RIGHT side 4, fall 2 | 128 | played, `PBNA56GS3H` | | |
  | SWITCH_RIGHT side 4, fall 5 | 128 | `W2Y7VERQP2` | 2,668,186 | cannot tell by the rules: two marbles reach the switch |
  | THREEWAY side 1, fall 2 | 636 | played, `BQ3UQ3ZHB8` | | |
  | THREEWAY side 1, fall 5 | 636 | `C6ZTR4SMOP` | 2,072,693 | would visibly miss: stops at the foot of the rail, which rises 5 |
  | THREEWAY side 3, fall 2 | 638 | `A824MX7G6P` | 2,653,506 | would visibly miss: stops at the foot of the rail, which rises 2 |
  | THREEWAY side 3, fall 5 | 638 | played, `EOBV5LC9L8` | | |

- **How the picks were chosen (measured).** For each unplayed shape: the courses that hold that shape alone, read valid under the narrowed rule, pass the set check, pass the reader's own hidden-goal test and the toolbar test (`probe_step_sample.unseen`), and pass s59-t66's 62 px guard. Among those, the ones where a marble down the step would miss by the track rules; where there are none, any. The pick is the middle one of that class in walk order. 12 picks would visibly miss. For the 2 GOAL_BASIN picks every candidate would finish anyway (143 of 143 and 145 of 145): the lower piece is the goal itself. For the 4 switch picks every candidate reads unmeasured (124, 130, 124 and 128): two marbles would reach the one switch.
- **The two "held in the switch" lines are inferred**, from the switch's own table: a SWITCH_LEFT entered by its side 4, and a SWITCH_RIGHT by its side 0, stops the marble against the lever. For the other two switch picks the marble would leave the switch by its side 2, and I did not follow it further.
- **Uploads (measured).** 18 of the 24 allowed, once. Manifest: `screenshots/step_sides/manifest.json`, with the 18 course files. A second run kept all 18 codes. Titles are `step-side-<name>`; a test checks no course's bytes hold the project's name.
- **The plan.** `scripts/night_plans/s59-step-sides.json`: 2 rounds of 9 codes, each code twice, 36 plays. The dry run fits both, about 20 minutes each, 40 in all (measured from the dry run).
- **The judge.** One line per run: the trails the reader found, the trail pixels on the step, the button, each trail's end against the goal, the burst last. Then a line per pick, a line per outcome (a), (b), (c), (d), (f), and a line per shape. With no play on disk it puts all 18 under (f) (measured).
- **Trail on the step: the judge's own count, beyond the brief.** The reader joins two trails that start at one pad into one trail (inferred from `trail.read`; s59-t64 inferred the same), so its trail count cannot show a second marble. The judge therefore also counts trail pixels in a disc of 14 px round the middle of the screen line from the pad to the lower piece, and reads 20 or more as a marble down the step, outcome (c). Measured on the runs on disk: 0 in 18 of 18 runs of the 9 played open-side courses that pass the 62 px guard. Under the guard it is not usable: `EOBV5LC9L8`'s step is 32 px long on screen and its two runs read 45 and 51, which by eye (one crop) is the trail's own start at the pad. Every pick passes the guard. No real frame has ever shown a marble on a step, so whether the count catches one is a guess; a test draws one.
- **What changed:** `scripts/probe_step_sides.py` (388 lines), `tests/test_probe_step_sides.py`, `scripts/night_plans/s59-step-sides.json`.
- **Evidence:** `uv run pytest tests/test_probe_step_sides.py -n 0`: 51 passed. `ruff check` on both files: all checks passed. `uv run python -m scripts.task_check s59-t69`: `s59-t69: in scope -- 3 files changed since open commit e3f03f0, all declared`.
- **Decisions made inside the task:**
  - The whole search was walked, not a stride of it, so the table's counts are exact and a rare shape cannot be missed.
  - The sampler stays in scratch and the picks are rows in the module, to keep the module under 400 lines. A test rebuilds each pick and holds it to its shape.
  - "Refused for the open side and for nothing else" is checked on main alone: main refuses the course with that reason, and reads it valid once the step is read as no connection (`read_as`, which patches the walk as `plan_unknowns.pad_steps` does). It agreed with branch `s59-t67`'s checker on all 14,868 courses (measured).
  - Two trails, or trail on the step, is outcome (c) even where the reader read a finish.
  - A pick whose two runs gave fewer than two results is (f); results that differ are (d); the judge takes no majority.
- **Caveats, and what is not verified:**
  - Whether the 18 codes load in the app. No emulator ran.
  - The 2 GOAL_BASIN picks cannot show a miss: a marble down the step would land in the goal. Only the trail on the step, or two marbles seen in the basin, could show it.
  - GOAL_BASIN side 2 has no pick at either fall. At fall 2 its courses stand 48.9 to 57.7 px from the pad, and in s59-t66 the reader read a goal 51.7 px from a pad into the goal (`YQSFNJONIJ`, first play). A lower cut for that one shape is the lead's call.
  - The report's outcomes are (a), (b), (c), (d) and (f); it declares no (e).
  - Nothing re-walks the search in the tests: the pass takes about six minutes.
- **To play and read (the main session):**
  - Play, from this worktree: `caffeinate -di uv run --directory /Users/colbykauk/Claude/Projects/traxgen/.claude/worktrees/s59-t69 python -m scripts.night --plan scripts/night_plans/s59-step-sides.json --until HH:MM`
  - Then: `uv run --directory /Users/colbykauk/Claude/Projects/traxgen/.claude/worktrees/s59-t69 python -m scripts.probe_step_sides --judge`
- **Next:** the plays, then the reading: one row per run and one line per shape, into this report's close.

## Close

- **What happened:**
  - The main session played the plan on 2026-12-21 from this worktree, on mains power: night record `screenshots/night/20261221-030840`, 2 rounds, 36 of 36 plays loaded, `stopped: plan finished: 2 rounds`, exit 0, `AC` 100% at both rounds. No worker ran beside it.
  - The lead read `round_02_judge.txt`, which holds all 18 picks (91 lines), built the table below from it line by line, and looked at the frames of the two boards whose step count was not 0.
- **Against the declared outcomes** (the judge's own verdict lines):
  - (a) a white button and one trail read into the goal in both runs: all 18 picks.
  - (b) a pale play button: none.
  - (c) a trail ending outside a goal, two trails, or trail on the step: none.
  - (d) the two runs differ: none.
  - (f) no result from two runs: none.
- **One row per run** (`round_02_judge.txt` of `20261221-030840`; the trail end is its distance from the goal; the burst is printed and decides nothing; the last column is the line in that file). In all 36: a white button and one trail, ending 4.1 to 32.2 px from the goal, inside the reader's 45 px circle. Trail pixels on the step: 0 on 32 runs, 9 and 7 on the other 4.

  | Pick | Code | Run | Button | Trails | Trail px on the step | Trail end | Burst | Verdict | Line |
  |---|---|---|---|---|---|---|---|---|---|
  | cross-s1-f2 | `GPLROZ27UV` | run_1 | white | 1 | 0 | 11.8 px | not_finished, 2 sparkles | finished | 1 |
  | cross-s1-f2 | `GPLROZ27UV` | run_2 | white | 1 | 0 | 19.8 px | finished, 30 sparkles | finished | 2 |
  | cross-s1-f5 | `I29OYX5RKE` | run_1 | white | 1 | 0 | 23.4 px | finished, 26 sparkles | finished | 4 |
  | cross-s1-f5 | `I29OYX5RKE` | run_2 | white | 1 | 0 | 23.0 px | finished, 28 sparkles | finished | 5 |
  | cross-s5-f2 | `S86A6Y4UXN` | run_1 | white | 1 | 9 | 31.3 px | finished, 30 sparkles | finished | 7 |
  | cross-s5-f2 | `S86A6Y4UXN` | run_2 | white | 1 | 9 | 26.0 px | finished, 30 sparkles | finished | 8 |
  | cross-s5-f5 | `OH8GFZERAZ` | run_1 | white | 1 | 0 | 25.1 px | finished, 35 sparkles | finished | 10 |
  | cross-s5-f5 | `OH8GFZERAZ` | run_2 | white | 1 | 0 | 32.2 px | finished, 28 sparkles | finished | 11 |
  | curve-s0-f2 | `9ELMUNEAA5` | run_1 | white | 1 | 0 | 12.6 px | finished, 29 sparkles | finished | 13 |
  | curve-s0-f2 | `9ELMUNEAA5` | run_2 | white | 1 | 0 | 8.2 px | finished, 32 sparkles | finished | 14 |
  | curve-s0-f5 | `EUEKX5L7ON` | run_1 | white | 1 | 0 | 13.4 px | finished, 32 sparkles | finished | 16 |
  | curve-s0-f5 | `EUEKX5L7ON` | run_2 | white | 1 | 0 | 12.6 px | finished, 31 sparkles | finished | 17 |
  | curve-s3-f2 | `JCD62ILTZD` | run_1 | white | 1 | 0 | 15.5 px | finished, 29 sparkles | finished | 19 |
  | curve-s3-f2 | `JCD62ILTZD` | run_2 | white | 1 | 0 | 22.1 px | finished, 33 sparkles | finished | 20 |
  | curve-s3-f5 | `9SZ588HU3I` | run_1 | white | 1 | 0 | 16.3 px | finished, 27 sparkles | finished | 22 |
  | curve-s3-f5 | `9SZ588HU3I` | run_2 | white | 1 | 0 | 20.1 px | finished, 31 sparkles | finished | 23 |
  | curve-s4-f2 | `S7GG3ZPQ8Q` | run_1 | white | 1 | 0 | 11.0 px | finished, 31 sparkles | finished | 25 |
  | curve-s4-f2 | `S7GG3ZPQ8Q` | run_2 | white | 1 | 0 | 19.9 px | finished, 35 sparkles | finished | 26 |
  | curve-s4-f5 | `AB64TRNL8O` | run_1 | white | 1 | 0 | 10.2 px | finished, 34 sparkles | finished | 28 |
  | curve-s4-f5 | `AB64TRNL8O` | run_2 | white | 1 | 0 | 12.4 px | finished, 29 sparkles | finished | 29 |
  | goal-basin-s0-f5 | `N3GRHPSJPJ` | run_1 | white | 1 | 0 | 17.2 px | finished, 22 sparkles | finished | 31 |
  | goal-basin-s0-f5 | `N3GRHPSJPJ` | run_2 | white | 1 | 0 | 22.2 px | finished, 9 sparkles | finished | 32 |
  | goal-basin-s4-f2 | `7RXSDHZZP3` | run_1 | white | 1 | 0 | 18.1 px | finished, 18 sparkles | finished | 34 |
  | goal-basin-s4-f2 | `7RXSDHZZP3` | run_2 | white | 1 | 0 | 20.9 px | finished, 35 sparkles | finished | 35 |
  | switch-left-s0-f2 | `UCHWHSATEH` | run_1 | white | 1 | 0 | 27.4 px | finished, 27 sparkles | finished | 37 |
  | switch-left-s0-f2 | `UCHWHSATEH` | run_2 | white | 1 | 0 | 27.4 px | finished, 29 sparkles | finished | 38 |
  | switch-left-s4-f5 | `SOQX76OBC6` | run_1 | white | 1 | 0 | 4.1 px | finished, 23 sparkles | finished | 40 |
  | switch-left-s4-f5 | `SOQX76OBC6` | run_2 | white | 1 | 0 | 7.4 px | finished, 8 sparkles | finished | 41 |
  | switch-right-s0-f2 | `DA4FAK3GCU` | run_1 | white | 1 | 0 | 12.5 px | finished, 28 sparkles | finished | 43 |
  | switch-right-s0-f2 | `DA4FAK3GCU` | run_2 | white | 1 | 0 | 12.0 px | finished, 30 sparkles | finished | 44 |
  | switch-right-s4-f5 | `W2Y7VERQP2` | run_1 | white | 1 | 0 | 10.3 px | finished, 28 sparkles | finished | 46 |
  | switch-right-s4-f5 | `W2Y7VERQP2` | run_2 | white | 1 | 0 | 11.3 px | finished, 28 sparkles | finished | 47 |
  | threeway-s1-f5 | `C6ZTR4SMOP` | run_1 | white | 1 | 0 | 13.2 px | finished, 35 sparkles | finished | 49 |
  | threeway-s1-f5 | `C6ZTR4SMOP` | run_2 | white | 1 | 0 | 9.7 px | finished, 28 sparkles | finished | 50 |
  | threeway-s3-f2 | `A824MX7G6P` | run_1 | white | 1 | 7 | 16.8 px | finished, 26 sparkles | finished | 52 |
  | threeway-s3-f2 | `A824MX7G6P` | run_2 | white | 1 | 7 | 13.5 px | finished, 30 sparkles | finished | 53 |

- **The two boards with trail pixels on the step.** `S86A6Y4UXN` (CROSS side 5, fall 2) read 9 on both runs, and `A824MX7G6P` (THREEWAY side 3, fall 2) read 7 on both. The judge calls 20 or more a marble on the step. By eye, each last frame shows one trail: it leaves the pad by its other port, goes down the rail, and passes through the lower piece beside the pad on its way to the goal. No trail runs from the pad down into that piece. (`screenshots/finish_frames/S86A6Y4UXN/run_1/after_11.png` and `run_2/after_11.png`; `A824MX7G6P/run_1/after_12.png` and `run_2/after_12.png`; each beside its `before.png`.) The few pixels are that route's own trail where it crosses the lower piece near the step (inferred: the count is the same on both runs of a board, and the lower piece is on the route).
- **One line per shape.** The 18 picks' shapes read "played as the rule says": CROSS side 1 (falls 2, 5), CROSS side 5 (falls 2, 5), CURVE side 0 (falls 2, 5), CURVE side 3 (falls 2, 5), CURVE side 4 (falls 2, 5), GOAL_BASIN side 0 (fall 5), GOAL_BASIN side 4 (fall 2), SWITCH_LEFT side 0 (fall 2), SWITCH_LEFT side 4 (fall 5), SWITCH_RIGHT side 0 (fall 2), SWITCH_RIGHT side 4 (fall 5), THREEWAY side 1 (fall 5), THREEWAY side 3 (fall 2). The 12 shapes played on 2026-12-20 stand as they were. GOAL_BASIN side 2, falls 2 and 5: no result, never played.
- **How much each play can show** (from the first half's table): 12 picks are boards where a marble down the step would have left the route and missed in view, so a finish there is evidence against a stepping marble. The 4 switch picks are boards where the rules cannot say what a stepping marble would do; one trail and an empty step is what speaks there. The 2 GOAL_BASIN picks would finish either way; only the empty step speaks there.
- **The burst.** It read not finished on 1 of the 36 runs while the trail was read into the goal. The burst decides nothing in this judge; s52 measured that screenshots can straddle it.
- **What changed:** this report. The code and the plan were committed in the first half (bbf8564).
- **Evidence:** the night record named above; `uv run python -m scripts.task_check s59-t69`, run before the commit that adds this close.
- **Decisions made inside the task:**
  - The lead wrote the reading itself from the judge file, and opened frames only for the two boards whose step count was not 0.
  - No pick for GOAL_BASIN side 2: the guard's cut was not lowered for one shape to get a board. An unplayed shape stays unplayed.
- **For the record:**
  - Every open side below a raised pad that the one-rail search holds has now been played, 30 shapes of 32, each on a board whose pad has another way out: 12 on 2026-12-20 (once, then a second time on 12-21) and 18 on 2026-12-21 (twice). In every play the pad sent no marble down the step.
  - GOAL_BASIN with its side 2 to the pad (140 courses at fall 2, 140 at fall 5) is unplayed and cannot be read by the camera as the courses stand. The narrowed rule should leave it UNMEASURED until a board shows it.
  - The count of one-rail courses whose open side no play had held was 6,832 in six piece-and-side pairs, not 5,564 in four (s59-t67's report left out CROSS side 1 and GOAL_BASIN side 2). After these plays it is 280.
  - The judge's step count reads a few pixels where the route itself crosses the lower piece near the step (7 and 9 px here, against a mark of 20). Named, not fixed.
  - `scripts/probe_step_sides.py` prints the shape table and judges any later play of its picks.
- **Friction:** none new. The first half's note stands: the sampler lives in scratch because the scope had no room for it.
- **Next:** a small task on top of branch `s59-t67`: make the lower piece's side part of the played shape, so GOAL_BASIN side 2 reads UNMEASURED, and say in its note that 30 of 32 shapes rest on plays. Then Colby's call on the narrowed rule.
