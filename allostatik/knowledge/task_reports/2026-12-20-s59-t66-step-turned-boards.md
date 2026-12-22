# s59-t66 — the three courses whose trail was lost behind a raised pad, turned and played; the step sample played a second time (boards, a plan and a reading; no checker or reader change)

**Status:** DONE

**In one paragraph:** The three step-sample courses whose trail was read ending outside the goal were turned half round, uploaded and played. Two of them, `7JYKF7CBWR` and `PNDV98O5I7`, read into the goal on both runs of the turned course (measured). The third, `PJ3DLR5LS2`, read into the goal once and outside it twice over three plays; in all three its trail has 613 to 654 pixels inside the goal's circle, and in the two read outside it the reader put the trail's end at the cannon, because the short stretch from the launch pad to the cannon was drawn faint and the basin stands beside the pad (measured; the cause is inferred). So all three courses finish, and the first readings were the camera or the reader, not misses. The 36 sample courses were played a second time: 35 read as on their first play, and the one that differed, `PNDV98O5I7`, read into the goal the second time. Every one of the 43 plays loaded with a white play button.

## Open (written before the work)

- **Goal:** s59-t64 found three step-sample courses read as misses while the finish burst fired (PJ3DLR5LS2, 7JYKF7CBWR, PNDV98O5I7), and inferred that each finished out of the camera's sight behind a raised launch pad. Build the three courses turned half round as s59-t64's note specifies them, upload them, and write a night plan that plays each twice and plays the 36 step-sample courses a second time, with a judge that reads every run by its trail. Then, after the main session plays the plan, read what it showed.
- **Scope:** `scripts/probe_step_turned.py`, `tests/test_probe_step_turned.py`, `scripts/night_plans/s59-step-turned.json`
- **Budget:** 3 uploads; one live plan of about 45 plays, run by the main session on mains power; one agent; about 2 hours
- **Done check:**
  1. *Step:* a probe module that builds the three turned courses from the rows in s59-t64's note, checks each offline (set check, the checker's verdict and pad step equal to the original's, the goal in view, no lower piece drawn close under a higher one), uploads the ones with no code yet, and judges played runs by trail; a night plan with the turned round (2 runs each) and the second play of the 36 sample courses; after the plays, the report says what each run read
  2. *True after:* each turned course has a share code in a manifest with its sha256; the plan dry-runs; after the plays the report holds one row per run for the 3 turned courses (6 runs) and one row per sample course comparing its first and second play (36), each naming the judge line or frame it came from
  3. *Miss cases:* a turned course that is not the same course (a piece or rail side not turned with it, so the checker asks different questions); a finish claimed from the burst alone; a turned course whose goal is still hidden counted as a reading; the second play compared against the declared reading and not against the first play; a pale button read as a miss; runs reported alike without both being read
  4. *Reads:* s59-t64's note on branch s59-t64 (allostatik/knowledge/docs/s60-unknowns.md, 'The boards that would settle it'); screenshots/step_sample/manifest.json and the sample's uploaded course files; night record 20261220-023305 for the first plays; after the live run, the new night record's judge files, probe json and frames
  5. *Check:* the judge prints one line per run with placement, the trail's end against the goal and the burst (the burst printed, never deciding); task_check says in scope; the new tests pass with -n 0
- **Outcomes declared before any live run:** (a) Expected for each turned course: a white play button, and in both runs one trail read ending in the goal. Then the first readings were the camera, and the three courses finish. (b) A turned course seen to miss in clear view in both runs (goal in view, trail ends outside it): that course does not finish; a pad that high over that route has a fault no rule holds, the checker passes a course that misses, and the shape goes to Colby with its frames. No rule is changed tonight. (c) A pale play button on a turned course: the turn changed what the app accepts, and the board says nothing about its original. (d) The two runs of a turned course differ: one play is not enough for that shape; a third play decides. (e) Second play of the 36 sample courses, expected: each reads as its first play did (33 read into the goal, the three above read outside it again, every button white). A course that reads differently the second time is named, and what the sample says about its shape is weaker by that much. (f) A reading the judge cannot tell, or a play that did not load, is no result and is replayed once.

## First half: boards built, uploaded and planned; nothing played yet (2026-12-21)

The task stays open. No emulator ran. Each claim is marked measured, inferred or guess.

- **The three turned courses.** Each is built from its original's uploaded bytes by `probe_twins.twin_of`: a half turn, then the slide s59-t64's row gives. Uploaded once, 3 of the 3 allowed. The manifest is `screenshots/step_turned/manifest.json`, with the three course files beside it. A second run of the command kept the codes and uploaded nothing. (Measured.)

  | Turned course | Code | sha256 (first 12) | Original | Slide after the half turn |
  |---|---|---|---|---|
  | `valid-07-turn180` | `XTTLUL934M` | `1ba919099225` | `PJ3DLR5LS2` | (0, 0) to (3, -2) |
  | `valid-20-turn180` | `G9SQGNUEAU` | `70e83626929b` | `7JYKF7CBWR` | (0, 0) to (-2, -1) |
  | `invalid-01-turn180` | `AOZMLUOOC6` | `34fbcc246165` | `PNDV98O5I7` | (0, 0) to (4, -8) |

- **The offline checks, all passed for all three (measured).** The set check. The checker gives the same status as for the original: valid, valid, and invalid for `PNDV98O5I7` and its turn (see the first caveat). `probe_twins.same_course` finds no difference. The reader's own hidden-goal test sees each goal. No lower piece is drawn under 62 px from a higher one.
- **Screen distances, from the reader's own screen map (measured; `uv run python -m scripts.probe_step_turned` prints every one).**

  | Course | Goal to the nearest higher piece, original | The same, turned | Nearest other lower piece to a higher one, original | The same, turned |
  |---|---|---|---|---|
  | `PJ3DLR5LS2` | 20.6 px (pad 7 up) | 110.0 px | none | none |
  | `7JYKF7CBWR` | 24.4 px (pad 7 up) | 110.7 px | 80.4 px | 172.6 px |
  | `PNDV98O5I7` | 92.6 px (THREEWAY 5 up) | 139.7 px | 32.0 px (CURVE under the pad 5 up) | 96.7 px |

- **s59-t64's rows against the courses turned here (measured).** All three rows hold the same pieces and the same rail as the course turned here: once both files list their pieces in one order, the bytes are equal. For `PJ3DLR5LS2` and `PNDV98O5I7` the row builds the same bytes outright. For `7JYKF7CBWR` the row's file lists the GOAL_RAIL and one CURVE in the other order, so its sha256 differs; `same_course` accepts both. The upload is the course turned from the original's bytes.
- **The plan.** `scripts/night_plans/s59-step-turned.json`: the three turned codes twice each, then the 36 sample codes once more in three rounds of 12, in the first night's order. The dry run fits 4 rounds, 8 + 14 + 14 + 14 = 50 minutes by the night's own estimate. (Measured from the dry run.)
- **The judges on today's disk (measured).** `--judge second` read the 36 first plays in 27 s: 33 finished, 3 missed, 36 not played twice. The three misses end 228.6, 81.8 and 97.3 px from their goals. `--judge turned` prints "no run on disk" for all three and puts them under (f).
- **What changed:** `scripts/probe_step_turned.py` (399 lines), `tests/test_probe_step_turned.py`, `scripts/night_plans/s59-step-turned.json`.
- **Evidence:** `uv run pytest tests/test_probe_step_turned.py -n 0`: 46 passed. `ruff check` on both files: all checks passed. `uv run python -m scripts.task_check s59-t66`: `s59-t66: in scope -- 3 files changed since open commit 2cdb764, all declared`. Two mutants in memory, each killed by its test: the guard's cut at 10 px, and a pale button not read as refused.
- **Decisions made inside the task:**
  - The guard measures every lower piece, not the goal alone, at one cut of 62 px. A goal-only guard would pass `PNDV98O5I7`'s original: its goal is 92.6 px from the nearest higher piece. What the pad covers there is the lower CURVE the route runs through, 32.0 px from the pad.
  - For `7JYKF7CBWR` the upload is the course turned from the original's bytes, not the bytes the note's row builds.
  - Each turned course's title is `step-<name>-turn180`. It names no project, because the title travels in the upload.
  - The first play of a sample course is the folder the first night's probe results name (`round_NN_probe.json` in `screenshots/night/20261220-023305`), not whichever folder sorts first.
  - A turned course needs two runs that gave a result. Results that differ are (d); the judge never takes a majority. A run that gave none (cannot tell, did not load) puts the course under (f) until its replay.
  - A pale play button reads "refused", whatever the frames show. It is never "missed".
  - The plan is a file, not a function in the module. The tests hold it to the two manifests, to the first plan's codes and to this report's outcome sentences, word for word.
- **Caveats, and what is not verified:**
  - Outcome (b) says "the checker passes a course that misses". For `PNDV98O5I7` that is true only of the corrected rule on branch `s59-t64`. On main, where this branch is cut, the checker reads `PNDV98O5I7` and its turned course invalid ("the app refuses the layout"), which the first play already contradicted: a white button and a play. (Measured.)
  - Whether the three new codes load in the app. No emulator ran in this half.
  - Whether a half turn changes how the app plays a course. Outcome (c) is there for it. (s59-t64 inferred it does not.)
  - The 62 px cut is cautious, not a measured boundary. It would also refuse sample layouts the reader read into the goal: `YQSFNJONIJ` (goal 51.7 px from its pad) and six courses with another lower piece 32.0 or 49.4 px from the pad. (Measured earlier in this task, from the 36 first plays.)
  - The module is 399 lines: under 400, not well under.
  - The upload went through `traxgen.uploader`, unchanged: the course bytes in a multipart body, with the headers that module always sends (Content-Type, x-unity-version, the app's own user-agent string, accept). Not Content-Type alone.
  - A play that was cut off before it wrote `frames.json` is not counted as a run.
  - `--judge second` prints all 36 courses after each sample round. The last round's judge file is the whole picture; the earlier two show "NOT PLAYED TWICE" for the courses not yet replayed.
- **To play and read (the main session):**
  - Play, from this worktree, because the judge module is only on branch `s59-t66`: `caffeinate -di uv run --directory /Users/colbykauk/Claude/Projects/traxgen/.claude/worktrees/s59-t66 python -m scripts.night --plan scripts/night_plans/s59-step-turned.json --until HH:MM`
  - Then: `uv run --directory /Users/colbykauk/Claude/Projects/traxgen/.claude/worktrees/s59-t66 python -m scripts.probe_step_turned --judge turned` and the same with `--judge second`.
- **Next:** the plays, then the reading: one row per run for the three turned courses and one row per sample course, into this report's close.

## Close

- **What happened:**
  - The main session played the plan on 2026-12-21 from this worktree, on mains power: night record `screenshots/night/20261221-014707`, 4 rounds, 42 of 42 plays loaded, `stopped: plan finished: 4 rounds`, exit 0, `AC` 100% at each round.
  - The turned round's judge put `XTTLUL934M` under (d), runs differ. As declared, it was played a third time: night record `screenshots/night/20261221-022518`, one round, one play, from a plan file in the session's scratch folder (the task's scope holds one plan file).
  - The lead read the two judge files, looked at the frames of `XTTLUL934M` (all three plays) and of `PNDV98O5I7` (both plays), and counted trail pixels inside the goal's circle with the reader's own mask and distance.
- **The turned courses, one row per run** (`round_01_judge.txt` of `20261221-014707`, lines 1 to 9; the third play is line 1 of `round_01_judge.txt` in `20261221-022518`):

  | Turned course | Original | Run | Button | Trail read | Burst (decides nothing) | Verdict |
  |---|---|---|---|---|---|---|
  | `XTTLUL934M` | `PJ3DLR5LS2` | run_1 | white | ends 174.7 px from the goal | finished, 12 sparkles | missed |
  | `XTTLUL934M` | `PJ3DLR5LS2` | run_2 | white | ends 19.4 px from the goal | finished, 9 sparkles | finished |
  | `XTTLUL934M` | `PJ3DLR5LS2` | third play | white | ends 172.7 px from the goal | finished, 30 sparkles | missed |
  | `G9SQGNUEAU` | `7JYKF7CBWR` | run_1 | white | ends 32.2 px from the goal | finished, 32 sparkles | finished |
  | `G9SQGNUEAU` | `7JYKF7CBWR` | run_2 | white | ends 28.5 px from the goal | finished, 33 sparkles | finished |
  | `AOZMLUOOC6` | `PNDV98O5I7` | run_1 | white | ends 19.6 px from the goal | finished, 35 sparkles | finished |
  | `AOZMLUOOC6` | `PNDV98O5I7` | run_2 | white | ends 15.4 px from the goal | finished, 33 sparkles | finished |

- **`XTTLUL934M`, looked at closely.** The course is a launch pad 7 up, a CANNON, two CURVEs, a 3-cell rail falling 7, and a GOAL_BASIN that stands beside the pad.
  - By eye, in all three plays the marble reaches the basin and the last frame's trail ends in it (`screenshots/finish_frames/XTTLUL934M/run_1/after_01.png` and `after_07.png`, `run_2/after_01.png` and `after_12.png`; the third play's frames are in `screenshots/finish_frames/XTTLUL934M/` itself).
  - Measured with the reader's own trail mask on each last frame: 654, 613 and 639 trail pixels lie within 45 px of the goal's point (run_1, run_2, third play), and the nearest is 1.5 px from it. 45 px is `trail.IN_GOAL_PX`.
  - Measured: in run_2 the trail holds 4,769 pixels and comes within 39.9 px of the pad's drawn point. In run_1 and the third play it holds 4,184 and 3,801 and comes no nearer than 80.8 and 76.3 px. The stretch from the pad to the cannon is missing from the mask in those two; by eye it is drawn faint there.
  - Measured: the reader put the trail's end at (766, 696) in run_2, in the basin, and at (681, 536) and (679, 539) in the other two, at the cannon.
  - Inferred: with the first stretch faint, the trail's basin end is the end nearest the pad (the basin stands beside the pad, 53 px from the pad's ground point), so the reader takes the basin end as the start and the cannon end as the finish. It reads the trail backwards.
- **Against the declared outcomes:**
  - (a) for `G9SQGNUEAU` and `AOZMLUOOC6`: a white button and a trail read into the goal in both runs. The first readings of `7JYKF7CBWR` and `PNDV98O5I7` were the camera.
  - (d) for `XTTLUL934M`: the runs differ, and the third play read outside the goal again. By the judge alone this board is not decided. By the pixel count and by eye it finished three times of three, and the two outside readings have one named cause. I count it a finish, as an inference and not as a judge's reading.
  - (b) and (c): none. No turned course was seen to miss in clear view, and no button was pale.
  - (f): none. Every play loaded and gave a reading.
  - (e): 35 of 36 sample courses read on their second play as on their first: 33 into the goal both times, and `PJ3DLR5LS2` and `7JYKF7CBWR` outside it both times, at the same distance (228.6 then 229.3 px; 81.8 then 82.0 px). `PNDV98O5I7` differed: outside the goal the first time (97.3 px), in it the second (10.4 px). By eye its two last frames look alike, the trail passing behind the raised pad into the basin (`screenshots/finish_frames/PNDV98O5I7/after_12.png` and `run_1/after_11.png`). Its second play's burst read not finished, 1 sparkle; the burst decides nothing here.
- **The 36 sample courses, first play against second** (`round_04_judge.txt` of `20261221-014707`; "px" is the trail end's distance from the goal; the last column is the line in that file). 35 alike, 1 different:

  | Sample course | Code | First play | Second play | Same? | Line |
  |---|---|---|---|---|---|
  | valid-01 | `NNYED8RR7Q` | finished, 25.2 px | finished, 21.4 px | alike | 1 |
  | valid-02 | `YQSFNJONIJ` | finished, 27.1 px | finished, 27.1 px | alike | 2 |
  | valid-03 | `JB56G4JXR6` | finished, 23.2 px | finished, 14.1 px | alike | 3 |
  | valid-04 | `3HZ5PGALGN` | finished, 6.5 px | finished, 11.1 px | alike | 4 |
  | valid-05 | `BVCNXFLSAQ` | finished, 9.4 px | finished, 7.6 px | alike | 5 |
  | valid-06 | `4C2H72EQLR` | finished, 5.2 px | finished, 8.2 px | alike | 6 |
  | valid-07 | `PJ3DLR5LS2` | missed, 228.6 px | missed, 229.3 px | alike | 7 |
  | valid-08 | `5YNXU4UOI9` | finished, 19.9 px | finished, 28.4 px | alike | 8 |
  | valid-09 | `F3HUL76UCF` | finished, 18.1 px | finished, 20.9 px | alike | 9 |
  | valid-10 | `5FV7CU9M4Y` | finished, 31.0 px | finished, 29.6 px | alike | 10 |
  | valid-11 | `KKHZHGEI2X` | finished, 27.6 px | finished, 26.8 px | alike | 11 |
  | valid-12 | `OF9MY2H3M3` | finished, 9.5 px | finished, 9.5 px | alike | 12 |
  | valid-13 | `5M7LVZZPOO` | finished, 30.2 px | finished, 22.9 px | alike | 13 |
  | valid-14 | `DPS8SBMYN5` | finished, 19.9 px | finished, 20.9 px | alike | 14 |
  | valid-15 | `5KG2XJ7WX9` | finished, 25.4 px | finished, 27.3 px | alike | 15 |
  | valid-16 | `E5WXEP666D` | finished, 19.9 px | finished, 18.3 px | alike | 16 |
  | valid-17 | `4L43ODVJB8` | finished, 15.8 px | finished, 15.8 px | alike | 17 |
  | valid-18 | `V8O5A4X7EV` | finished, 11.2 px | finished, 14.8 px | alike | 18 |
  | valid-19 | `C7EJZMZQVO` | finished, 10.7 px | finished, 11.0 px | alike | 19 |
  | valid-20 | `7JYKF7CBWR` | missed, 81.8 px | missed, 82.0 px | alike | 20 |
  | valid-21 | `V6BRLQQYYJ` | finished, 9.2 px | finished, 9.2 px | alike | 21 |
  | valid-22 | `HECG9JNTUL` | finished, 17.2 px | finished, 23.1 px | alike | 22 |
  | valid-23 | `T935CBKSNV` | finished, 19.7 px | finished, 20.8 px | alike | 23 |
  | valid-24 | `88OEVMBZ97` | finished, 24.4 px | finished, 22.0 px | alike | 24 |
  | invalid-01 | `PNDV98O5I7` | missed, 97.3 px | finished, 10.4 px | different | 25 |
  | invalid-02 | `FEUOKUC8CP` | finished, 8.0 px | finished, 13.4 px | alike | 26 |
  | invalid-03 | `EOBV5LC9L8` | finished, 24.5 px | finished, 22.3 px | alike | 27 |
  | invalid-04 | `DFSLMAX4OK` | finished, 9.3 px | finished, 8.3 px | alike | 28 |
  | invalid-05 | `CAWDCMAF2D` | finished, 14.3 px | finished, 14.4 px | alike | 29 |
  | invalid-06 | `BQ3UQ3ZHB8` | finished, 12.9 px | finished, 13.3 px | alike | 30 |
  | invalid-07 | `K9ELPIWNHR` | finished, 20.4 px | finished, 17.4 px | alike | 31 |
  | invalid-08 | `RHU398QGP8` | finished, 13.8 px | finished, 13.6 px | alike | 32 |
  | invalid-09 | `MOIAY6E52D` | finished, 11.4 px | finished, 11.4 px | alike | 33 |
  | invalid-10 | `K4J6Q3VABF` | finished, 20.3 px | finished, 13.8 px | alike | 34 |
  | invalid-11 | `PBNA56GS3H` | finished, 15.4 px | finished, 12.7 px | alike | 35 |
  | invalid-12 | `E2EM8FJWG4` | finished, 7.8 px | finished, 7.8 px | alike | 36 |

- **What changed:** this report. The code and the plan were committed in the first half (3e30212).
- **Evidence:** the two night records named above; `uv run python -m scripts.task_check s59-t66`, quoted in the commit that adds this close.
- **Decisions made inside the task:**
  - The lead wrote the reading itself, without sending the builder back in: the facts were three judge files and two sets of frames.
  - The third play ran from a plan file in the scratch folder. The night copies a plan into its `night.json`, so the record holds it.
  - `XTTLUL934M` is reported as the judge read it (runs differ) and, separately, as the pixels and the frames show it (a finish each time). The judge's line is not overruled in the table.
- **For the record:**
  - The three step-sample courses read as misses on 2026-12-20 (`PJ3DLR5LS2`, `7JYKF7CBWR`, `PNDV98O5I7`) finish. Turned half round, two read into the goal twice and the third has its trail inside the goal's circle in three plays of three (measured), read into it once. s59-t64's inference holds; no course the step rule calls valid was seen to miss in clear view.
  - Each of the 36 step-sample courses has now been played twice. 35 read the same both times. A single play was repeatable here.
  - A third reader fault, named and not fixed: where a goal stands beside a raised launch pad and the first stretch of the trail is drawn faint, the reader takes the goal end of the trail as its start and reads a finish as a miss (`XTTLUL934M`, two plays of three). The cautious way round. It joins the two s59-t64 named: a goal hidden behind a raised pad, and a trail partly hidden by one.
  - The app draws the stretch of trail from a launch pad into a CANNON faint in some plays and solid in others (seen on `XTTLUL934M`; cause unknown). `UYKOZ983K9`, rejected on the night of 2026-12-20, also holds a cannon (s59-t63's report).
  - `scripts/probe_step_turned.py --judge second` compares any later play of a sample course with its first; it can be reused for a third play.
- **Friction:** a declared outcome that says "a third play decides" met a judge that, rightly, never takes a majority. The third play added a reading and decided nothing by the judge's rule. An outcome of that kind should say who decides and from what: here, the frames and a pixel count.
- **Next:** none for this task. The trail reader's three faults beside raised pads want one task of their own, after Colby's call on the reader fix (s59-t63, s59-t68).
