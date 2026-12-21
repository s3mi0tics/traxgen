# s59-t66 — the three courses whose trail was lost behind a raised pad, turned and played; the step sample played a second time (boards, a plan and a reading; no checker or reader change)

**Status:** open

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
