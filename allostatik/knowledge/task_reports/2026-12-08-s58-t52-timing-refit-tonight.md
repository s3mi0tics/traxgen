# s58-t52 — piece timing refitted with tonight's runs

**Status:** DONE

**In one paragraph:** Tonight's runs nearly double the trail fit: 27 runs before 22:43, 49 now. That gives race mode its predictions. Without tonight's runs the fit had one goal-basin course and no rail drop, so it could not time any race board. With them, the race boards' predictions are exactly what s58-t44 wrote, because t44 already fitted these same 49 runs. Long_1, long_2 and long_3 spread 0.14, 0.16 and 0.24 s. The control runs 2.09, 2.92 and 3.76 s. The fit got surer, not more accurate. Per-piece errors shrink by a quarter to two fifths. On the 25 old runs it predicts 0.30 s against 0.33 s before, which is inside the noise. On tonight's 22 runs it does no better than guessing the mean (0.50 against 0.48 s). The limit is the model, not the amount of data. Courses with the same pieces differ by 0.35 s per run, which matches the fit's own scatter. Tonight's frames also came slower: 8 of 22 runs were more than 0.8 s apart, against none before.

## Open (written before the work)
- **Goal:** Tonight added dozens of played runs with frame times (deliver rounds, boards, races). Refit `piece_timing`'s trail fit with them and report whether the held-out error moves, so race mode's predictions rest on the most data.
- **Scope:** this report only.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* run `piece_timing` (trail fit) as s58-t26 left it, on the runs before tonight (`--before` or by folder date) and on all runs now; compare runs used, per-kind times and held-out error.
  2. *True after:* a before/after table, and the race-search boards' predicted times recomputed under the new fit.
  3. *Miss cases:* tonight's runs not picked up because of where they are stored; runs counted twice; a better error claimed from the training runs.
  4. *Reads:* `scripts/piece_timing.py`, tonight's deliver and finish-frames folders, `screenshots/race_search/race_search.json`.
  5. *Check:* each number names the command that printed it.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

Commands, cited by letter below. All ran from this worktree with `--screens` (or a constant) pointing at the main checkout's `screenshots/`. The scratch scripts are outside the repo and write nothing.

- (A) `uv run python -m scripts.piece_timing --screens /Users/colbykauk/Claude/Projects/traxgen/screenshots`: the tool, unchanged, on all runs.
- (B) `uv run python /private/tmp/claude-501/s58-t52/refit.py`: runs `collect` unchanged once per clock and logs what happened to each run. It splits runs by frames.json's time (before 2026-12-07 22:43, or after), then prints `compare` for each half, held-out errors on the same runs, a forward test, and the race boards through `race_search.model_of` / `predict` / `spread_error`. Snapshot: frames.json written before 2026-12-08 00:43:20.
- (C) `uv run python /private/tmp/claude-501/s58-t52/tonight.py`: lists tonight's frames.json files that `runs()` skips, and tonight's codes `course_index` does not know.
- (D) `uv run python /private/tmp/claude-501/s58-t52/extend.py`: adds those courses to the index and reruns the trail collect.
- (E) `uv run python -m scripts.piece_timing --screens ... --runs`: each run's held-out prediction.
- (F) `python3 /private/tmp/claude-501/s58-t52/spacing.py`: frame spacing per run, and runs of courses with the same pieces, read from (E)'s output.

- **What happened:**
  - *Does `collect` pick up tonight's runs?* Mostly. Tonight 82 frames.json were written before the snapshot (C). Of those, 17 have no frames at all: the 00:08 and 00:36 deliver rounds failed with `adb ... force-stop timed out` and saved only the error (C). `runs()` skips them correctly. The other 65 are read (B). 22 of them are timed by the trail. The 43 left out: 13 boards with more than one launch pad, 11 with no known course, 8 that did not finish, 5 with the goal hidden under a level, 3 with a stalled finish bracket, and 3 the checker calls unmeasured (B).
  - *The 11 "no known course" runs are a storage miss.* Their manifests keep entries under `"boards"` (rail_limit, switch_side2), as one top-level object (small_level), or inside `"pairs"` (corpus_rails). `course_index` reads only a top-level list or `"rows"`. The deliver grader's control `KN6F459ZR3` has no course file at all. Adding all ten codes gains no runs: each is then left out for another reason (D). Of the ten codes, two are multi-pad boards, four are unmeasured by the checker, three did not finish, and the control's lone plate is a layout the trail cannot read (D). So the miss costs nothing tonight.
  - *Checked against counting twice.* No two trail-timed runs share a frames.json, and every course was trail-timed once (B). Every run's frames.json and before.png fall on the same side of 22:43 (B). No run counted as before had its course file written tonight (B).
  - *Two odd readings checked by eye.* D4TXTV7CQG reads 0.27 s (finished before the first frame). Its first frame, 0.53 s after the tap, already shows the trail from the pad through the cannon and rail into the basin. The cannon shot is that fast, so the reading is real. LI55WVPBFZ reads 2.08 s. Its frames came 1.15 s apart. At 1.54 s the marble is still entering its goal rail. So the finish lies between 1.54 and 2.61 s, and 2.08 is that bracket's middle. The reading is real but coarse.
  - *Per-piece times, trail fit, before against all* (B, "trail fit: before vs all"). Every course was played once, so runs = courses.

    | term | before s | +- | courses | all s | +- | courses |
    |---|---|---|---|---|---|---|
    | base | 0.40 | 0.62 | 27 | 0.59 | 0.41 | 49 |
    | CANNON | -0.20 | 0.29 | 5 | -0.28 | 0.22 | 10 |
    | CROSS | 0.35 | 0.20 | 6 | 0.22 | 0.14 | 11 |
    | CURVE | 0.15 | 0.21 | 7 | 0.14 | 0.15 | 21 |
    | DROP | 0.41 | 0.46 | 3 | 0.07 | 0.35 | 4 |
    | SPIRAL | 0.70 | 0.53 | 8 | 0.60 | 0.38 | 11 |
    | SWITCH_LEFT | 0.38 | 0.28 | 4 | 0.28 | 0.18 | 6 |
    | SWITCH_RIGHT | 0.33 | 0.25 | 5 | 0.31 | 0.15 | 8 |
    | THREEWAY | 0.01 | 0.40 | 5 | 0.05 | 0.24 | 8 |
    | CATCH | inside DROP + SPIRAL | | 11 | inside DROP + SPIRAL | | 15 |
    | rail | -0.09 | 0.36 | 8 | -0.03 | 0.35 | 17 |
    | rail cell | 0.34 | 0.11 | 8 | 0.30 | 0.13 | 17 |
    | rail drop (stacker) | no run | | 0 | -0.21 | 0.15 | 6 |
    | GOAL_BASIN | -0.62 | 0.43 | 1 (thin) | 0.13 | 0.23 | 9 |
    | GOAL_RAIL | in the base | | 26 | in the base | | 40 |

    The "all" column is identical to (A)'s trail column and to the estimates s58-t44 saved in `race_search.json`. Every piece time agrees across the two fits within its error. Only GOAL_BASIN moves by more than one error, and it rested on a single course. One run's scatter rose from 0.28 to 0.35 s (B, `sqrt(rss/dof)`), which is why the rail terms' errors did not shrink.
  - *Held out, one course at a time* (B; the stop-square rows are in (A) and (B) unchanged in meaning):

    | runs predicted | before fit (27 runs) | all fit (49 runs) | guessing the mean |
    |---|---|---|---|
    | its own runs, by kind | 0.33 s (25 of 27) | 0.44 s (49 of 49) | 0.51 / 0.50 s |
    | its own runs, by piece count + rail cells | 0.37 s | 0.43 s | 0.51 / 0.50 s |
    | the same 25 old runs, by kind | 0.33 s | 0.30 s | 0.51 / 0.52 s |
    | tonight's 22 runs, by kind | 0.58 s, forward (16 of 22) | 0.50 s, held out | 0.51 / 0.48 s |

    "Forward" means the before fit, which never saw tonight's runs, predicting them. It cannot predict 6 of them, because they hold a rail drop and it had none. The headline number rises from 0.33 to 0.44 s only because tonight's runs are harder to predict. On the same old runs the error falls 0.03 s. An rms over 25 runs is itself uncertain by about 14%, roughly 0.05 s, so this is no real change.
  - *Why tonight's runs are harder* (F).
    - The frames came slower. Before 22:43 every timed run had frames 0.54 to 0.65 s apart. Tonight the median is 0.69 s, and 8 of 22 runs were over 0.8 s, up to 1.19 s.
    - One of those runs, LI55WVPBFZ, is the worst error in the set: +1.41 s. Without it the all-fit held-out rms would be 0.39 s instead of 0.44 s (F; not refitted).
    - The deeper limit is the model. Eleven groups of courses have exactly the same pieces, so the fit must give each group one time. Within those groups, runs differ by 0.35 s (pooled over 18 degrees of freedom, F). That matches the fit's own scatter. The pieces explain what they can, and the rest is route shape, or the run, or the clock. No course was replayed, so those three cannot be told apart yet.
  - *Race-search boards* (B; seconds after the tap; +- is the model error, which grows as a route leaves the runs the fit has seen):

    | board | code | as s58-t44 wrote it (49 runs) | before fit (27 runs) | all fit now (49 runs) |
    |---|---|---|---|---|
    | long_1 | 3E67PCMAGD | 3.11, 3.19, 3.25 (+-0.75 to 0.77); spread 0.14 +- 0.13 | no time: no run had a rail drop | same as t44 |
    | long_2 | K3OVXQHUT2 | 3.10, 3.14, 3.26 (+-0.73 to 0.75); spread 0.16 +- 0.19 | no time: GOAL_BASIN on 1 course, fewer than 3 | same as t44 |
    | long_3 | ALUF2MWTKB | 3.02, 3.24, 3.26 (+-0.72 to 0.73); spread 0.24 +- 0.16 | no time: GOAL_BASIN, as above | same as t44 |
    | control | SA2MGV89RR | 2.09, 2.92, 3.76 (+-0.29, 0.49, 0.52); spread 1.67 +- 0.43 | ca 1.97 +- 0.40; cb no rail drop; cc GOAL_BASIN | same as t44 |

    The predictions are unchanged because the fit is unchanged: no new trail-timed run landed after t44 refitted. Tonight's runs matter here in a different way. Without them, no race board could be predicted at all.
- **What changed:** this report only. Scratch scripts and their output are in `/private/tmp/claude-501/s58-t52/`, outside the repo. Nothing under `screenshots/` was written: `race_search` was not rerun, because it rewrites its manifest.
- **Evidence:**
  - (A) prints `timed by the trail: 49 runs (49 courses)` and the trail column above. (B)'s "ALL" block prints the same lines.
  - (B) prints `per-run log matches collect's own counts: yes`. This checks that the per-run reasons sum to `collect`'s own `left_out`.
  - (D) prints `trail collect with the added codes: 49 runs`.
  - task_check: `s58-t52: in scope -- 1 files changed since open commit ff51821, all declared`
- **Decisions made inside the task:**
  1. "Before" means frames.json was written before 2026-12-07 22:43, per the brief. Both halves use today's course index. That is safe: (B) found no run counted as before whose course file was written tonight. The snapshot (00:43:20) kept the deliver round still running at 00:36 from changing the numbers mid-run. That round had saved only failed attempts anyway (C).
  2. I compared on the same runs, and forward, not only the headline held-out error. The two halves predict different runs, so comparing their headline numbers mixes harder data with a worse fit.
  3. The race predictions come from `race_search`'s own functions in a scratch script. Rerunning `race_search` would rewrite `screenshots/race_search/`.
  4. I left LI55WVPBFZ in the fit. It passes the tool's own stall rule. Dropping or weighting slow-frame runs is a change to the code (Next).
- **For the record:**
  1. `plan.md`, *What is true now*, run timing: "**Tonight's runs bring the trail fit to 49 runs, up from 27** (s58-t52). Per-piece errors shrink by a quarter to two fifths, and the times agree with the old ones within their errors. GOAL_BASIN went from 1 course to 9, and the rail drop from none to 6 (-0.21 +- 0.15 s per stacker). Accuracy did not improve. On the old runs, held-out error went from 0.33 to 0.30 s, which is noise. On tonight's runs the fit is no better than guessing the mean (0.50 against 0.48 s). The floor is 0.35 s: courses with exactly the same pieces differ by that much. Without tonight's runs no race board could be predicted. With them, s58-t44's predictions stand."
  2. Broken window, not fixed: `analyze_run_times.course_index` reads only a manifest's top-level list or `"rows"`. Measurement boards keep entries under `"boards"`, `"pairs"` or as one object, so their runs read as "no known course". Tonight this lost no fitted run (s58-t52, D), but the miss is silent. The control `KN6F459ZR3` is never indexed either, and the trail cannot read its lone plate.
  3. The 00:08 and 00:36 deliver rounds on 12-08 saved 17 frames.json with only an error (`adb ... force-stop timed out`) and no frames.
- **Friction:** None that cost time. The worktree refuses compound shell commands, so every check is a scratch file run in its own call.
- **Next:**
  1. Replays are what can tell run-to-run noise from route shape. s58-t26's replay plan (12 courses x 3 plays) is still the cheapest way. Until then the 0.35 s floor cannot be split.
  2. Make the fit account for slow frames. Either weight each run by its bracket width, or leave out runs whose frames are more than about 0.8 s apart. LI55WVPBFZ alone adds about 0.05 s to the held-out error. This is a `piece_timing` change for its own task.
  3. For the race-board play (s58-t44's Next): suppose the 0.35 s is run-to-run. Then three equally fast routes would still show a spread of about 0.6 s on one run, on average (1.69 x 0.35 s, the expected range of three draws). That equals t44's declared bound of one frame gap. So judge a board by each route's mean over its 3 plays, not by one run's spread.
