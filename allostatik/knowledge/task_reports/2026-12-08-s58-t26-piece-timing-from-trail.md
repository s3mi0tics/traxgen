# s58-t26 — piece timing from the trail, not the stop square

**Status:** DONE

**In one paragraph:** `piece_timing` now fits run time two ways, side by side. The stop-square fit is the old one. The trail fit ends each run where the marble's trail stopped moving in its goal, read by `race_result`'s reader on the run's one route. The trail fit is better. Held out one course at a time, it predicts a run to 0.38 s, against 0.63 s for the stop square (0.59 s on the same runs). Its per-kind times are about the same as the stop square's, with errors about 40% smaller. The base drops from 4.90 s to 0.29 s, because the stop square ends on average 4.55 s after the marble rests. It uses 47 runs against 54. It cannot time the funnel at all: every funnel run on disk hides its goal under the level. `--plan` now serves the trail fit and picks only courses whose goal the trail can see.

## Open (written before the work)
- **Goal:** s58-t18 found the stop square ends 4.0 to 4.8 s after the marble rests in its goal, so `piece_timing`'s fit mostly measures the wait after a finish; refit it on finish times read from the trail.
- **Scope:** `scripts/piece_timing.py`, `tests/test_piece_timing.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* use `scripts/race_result.py`'s finish reader (the trail's far end stops moving) on every tap-timed run on disk, and fit per-kind times on those.
  2. *True after:* `piece_timing` reports both fits, stop-square and trail, with their held-out errors, and the replay plan (`--plan`) uses the trail fit.
  3. *Miss cases:* runs the trail cannot time dropped without a count; a finish time taken from the burst; the held-out error computed on the training runs.
  4. *Reads:* the tap-timed runs on disk, `scripts/race_result.py`, `scripts/piece_timing.py`.
  5. *Check:* the test pins the trail finish time on two saved runs, and the real run prints both fits with how many runs each used.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - *The reader.* `race_result.read_run` on one lane: the walked route's pieces, launch pad first, goal last, raised to their heights (`lanes_for`). On OA59BR6E6Y and 5RQ7ODFG6K it gives 0.855 and 1.469 s, the same as s58-t18 read from race.json's lanes.
  - *A first run before any guard.* Five runs read frame 0, 0.25 to 0.32 s after the tap. All five have their goal drawn under a level, and three are the funnel runs (7.9 to 9.6 s by the stop square). The trail stops on the level above the goal, so the reader times the wrong point. These runs are now left out and counted.
  - *Frame 0 is sometimes real.* CY59968DSE (0.32 s) and M7G2EPUMJ8 (0.27 s) also read frame 0. I looked at their frames. In the first frame, 0.55 to 0.64 s after the tap, the marble already rests on its goal rail. On M7G2EPUMJ8 the cannon has already fired. So these readings are right, and the clock is coarse: routes finish 0.3 to 2.4 s after the tap, timed in frames about 0.6 s apart.
  - *Stalled brackets.* Three runs are left out because the finish lies in a capture gap wider than 1.5 times the run's usual spacing. This is the stop square's own rule. 4EGB9EWYMZ's first frame came 1.0 s after the tap (spacing 0.56 s). S8Y8J8V68X had a 0.91 s gap (spacing 0.55 s). YYXPAKYOVJ's first frame came 3.65 s after the tap.
  - *The two fits* (`uv run python -m scripts.piece_timing`, main checkout's `screenshots/`, 2026-12-08):

    | term | stop square s | +- | trail s | +- | runs (stop / trail) |
    |---|---|---|---|---|---|
    | base | 4.90 | 0.68 | 0.29 | 0.40 | 54 / 47 |
    | CANNON | 0.22 | 0.35 | -0.07 | 0.21 | 12 / 10 |
    | CROSS | 0.30 | 0.23 | 0.34 | 0.14 | 11 / 11 |
    | CURVE | 0.21 | 0.24 | 0.22 | 0.14 | 22 / 21 |
    | DROP | 0.07 | 0.56 | 0.26 | 0.33 | 4 / 4 |
    | SPIRAL | 0.79 | 0.62 | 0.77 | 0.35 | 10 / 9 |
    | SWITCH_LEFT | 0.21 | 0.28 | 0.35 | 0.17 | 7 / 6 |
    | SWITCH_RIGHT | 0.10 | 0.26 | 0.37 | 0.14 | 8 / 8 |
    | THREEWAY | 0.18 | 0.39 | 0.19 | 0.23 | 9 / 8 |
    | THREE_ENTRANCE_FUNNEL | 3.28 | 0.71 | - | - | 3 / 0 |
    | CATCH | inside DROP + SPIRAL + funnel | | inside DROP + SPIRAL | | 17 / 13 |
    | rail | 0.17 | 0.52 | 0.18 | 0.34 | 23 / 17 |
    | rail cell | 0.25 | 0.20 | 0.25 | 0.12 | 23 / 17 |
    | rail drop (stacker) | 0.36 | 0.35 | 0.21 | 0.21 | 7 / 6 |
    | GOAL_BASIN | -0.62 | 0.65 | -0.72 | 0.38 | 8 / 7 |
    | GOAL_RAIL | in the base | | in the base | | 46 / 40 |

  - *Held out, one course at a time* (each run predicted from a fit to the other courses):

    | fit | runs | by piece kind | by piece count + rail cells | guessing the mean |
    |---|---|---|---|---|
    | stop square | 54 | 0.63 s | 0.84 s | 0.92 s |
    | trail | 47 | 0.38 s | 0.40 s | 0.50 s |
    | stop square, the trail's runs | 46 | 0.59 s | 0.51 s | 0.58 s |

    Residual rms: stop square 0.48 s, trail 0.28 s. In each row one run (IRYLILSQ3C, the GOAL_BASIN course with no rail drop) cannot be predicted by kind.
- **What the numbers say, plainly:**
  - The stop square ends 4.55 s after the trail's finish on average (sd 0.39 s, 3.73 to 5.57 s, 46 runs timed both ways). That wait is nearly the same on every run, so the refit mostly moves the base, 4.90 to 0.29 s. Per-kind times agree between the fits within their errors.
  - What the wait does do is add scatter. Its sd of 0.39 s includes both clocks' own frame gaps (about 0.17 s each), so the wait itself varies by about 0.3 s. On the same 46 runs, the stop square's kind fit predicts no better than guessing the mean (0.59 against 0.58 s). The trail's predicts 24% better than the mean (0.38 against 0.50 s). So the wait's scatter was hiding the pieces.
  - What limits the trail fit is the frame gap. Its residual is 0.28 s. A 0.6 s gap alone gives about 0.17 s, so about 0.22 s comes from the run itself or the model. Each course was played once, so the two cannot be told apart yet.
  - By kind (0.38 s) now beats piece count (0.40 s), for the first time, but only just.
  - Thin spots. The funnel has no trail time: all three funnel runs hide their goal. CATCH still cannot be split from DROP and SPIRAL. GOAL_BASIN's -0.72 s and the rail drop's 0.21 s rest on one course: six of seven basin runs also carry two rail drops, and IRYLILSQ3C, the seventh, cannot be predicted when held out. Their sum, basin plus two drops, is the better-known number. CANNON -0.07 +- 0.21 s means a cannon adds no time that shows; its shot is fast.
- **What changed:**
  - `scripts/piece_timing.py`: a `Timer` choice (stop square or trail) for `collect`; `trail_time` and `trail_blind`; `leave_one_course_out` replaces `leave_one_out`, for both fits; the table prints both fits side by side; a third held-out row (the stop square on the trail's runs); the mean wait after the finish; `--runs` prints each run by both clocks. `--plan` starts from the trail-timed runs and its pool keeps only courses whose goal the trail can see.
  - `tests/test_piece_timing.py`: 25 tests (22 before). New: a replayed course is held out whole; on five saved runs linked by name, the trail times three (0.855, 1.469, 1.434 s) and counts the hidden goal and the stalled bracket; the stop square times the same runs 4 to 5 s later; the command prints both fits; the plan never picks the hidden-goal funnel course.
- **Evidence:**
  - `uv run pytest tests/test_piece_timing.py -n 0 -q`: `25 passed in 10.11s`.
  - `uv run ruff check scripts/piece_timing.py tests/test_piece_timing.py`: `All checks passed!`
  - Mutants, run by hand, each caught: hidden goals not refused (2 tests fail); stalled brackets kept (1 fails); held out by run instead of by course (1 fails).
  - `uv run python -m scripts.piece_timing` and `--plan` run on the main checkout's data, about 40 s each (the trail reads every frame of every run). The tables above are from that run.
  - task_check: `s58-t26: in scope -- 3 files changed since open commit 6be79de, all declared`
- **Decisions made inside the task:**
  1. `--plan` switched to the trail fit. The brief's rule was to switch unless the trail fit is worse or uses far fewer runs. It is better, and uses 47 runs against 54. The plan's pool now leaves out courses whose goal the trail cannot see, or a replay could never be timed.
  2. The plan's new picks: `N7CAVOU8HS RDTYHUVNK5 CM6U8242HX 7CFXI22Y94 DJKPOAOJBI K79A43AGEK AZDMC4ELTD VO7GUW9ONK UT8VEUBQC8 SN6DIVM8ZQ YOOHOJH6DS IRYLILSQ3C`, 3 plays each. s58-t8's funnel pick `7JOAGFVDRQ` and catch pick `7OB4EK56X7` are gone. The first hides its goal; the trail cannot read the second's layout (a CATCH with no drop piece over it). So the funnel's time stays the stop square's: 3.28 +- 0.71 s. Since the wait is nearly constant, a per-kind time from the stop square should carry over.
  3. The trail fit does not need the stop square. CIK3YV3KM5, whose stop-square bracket stalled, is in the trail fit.
  4. Hidden goals come from `trail.layout_and_hidden`, the reader the verdicts already use. A course it cannot lay out is also left out, with its reason.
  5. Held out is one course at a time for both fits. Today every course was played once, so the numbers equal the old leave-one-out. They will differ once replays land.
  6. The saved-run tests use five runs linked into a temporary folder, named in the test, not the whole disk. Reading every run takes about 40 s per call.
- **For the record:**
  1. `plan.md`, *What is true now* (replaces the run-timing bullet): "**Run timing is read from the trail** (s58-t26). The stop square ends 4.55 s after the marble rests (sd 0.39 s, 46 runs), so the old fit's 5.5 s was mostly that wait. Timed by trail over 47 runs, a route finishes 0.3 to 2.4 s after the tap. Per-kind times barely move (curve 0.22, cross 0.34, spiral 0.77, rail cell 0.25 s), with errors about 40% smaller. Held out one course at a time, the trail fit predicts a run to 0.38 s, against 0.63 s for the stop square and 0.50 s for guessing the mean. The frame gap (about 0.6 s) limits it. The funnel cannot be timed by trail on any course on disk: its goal is hidden."
  2. `plan.md`, #45: "s58-t26: `--plan` serves the trail fit. Replay command: `uv run python -m scripts.probe_finish_frames --link --runs 3 N7CAVOU8HS RDTYHUVNK5 CM6U8242HX 7CFXI22Y94 DJKPOAOJBI K79A43AGEK AZDMC4ELTD VO7GUW9ONK UT8VEUBQC8 SN6DIVM8ZQ YOOHOJH6DS IRYLILSQ3C`. It supersedes s58-t8's. Timing the funnel by trail needs a funnel course whose goal is not under the level, which is a new upload."
  3. `environment.md`, s57 tools line for `piece_timing`: it prints both fits side by side; `--plan` serves the trail fit; both take about 40 s.
- **Friction:** Data landed while the task ran: "no known course" went from 6 to 9 between two runs. The fitted runs stayed at 54 and 47. The trail reader costs about 0.75 s per run, so the saved-run tests had to move to a small linked copy.
- **Next:** play the new replay plan (36 runs, one cold boot), then rerun `uv run python -m scripts.piece_timing`. Outcomes to declare before it runs: every play finishes; the trail times every play (none of the picks hides its goal); CM6U8242HX (5 curves) finishes later than UT8VEUBQC8 (rail only). Separately, if race mode needs the funnel: have the generator build a funnel course whose goal is not under the level.
