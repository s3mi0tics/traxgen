# s59-t69 — one played course for every open side below a raised pad that no play has held (boards, a plan and a reading; no checker or reader change)

**Status:** open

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
