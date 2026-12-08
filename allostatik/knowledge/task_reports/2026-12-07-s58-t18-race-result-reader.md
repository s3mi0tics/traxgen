# s58-t18 — race result reader

**Status:** DONE

**In one paragraph:** `scripts/race_result.py` reads a race board's saved runs and says when each route's marble finished. Each time comes from that route's own trail reaching its end inside its goal, never from the burst. Each time carries an error of half the frame gap, and each run gets a spread (latest minus earliest). The race boards had not been played when this closed, so the command says so and prints the play command. On OGIVHBFRK7's run_2 (three launch pads, six marbles), all six finished between the same two frames, 0.73 s apart. The reader also found that the stop square is not the run time: on the race routes' solo runs the marble rests in its goal 0.8 to 2.1 s after the tap, and the stop square ends about 4 to 4.8 s later.

## Open (written before the work)
- **Goal:** Read a race board's frames and say when each route's marble finished, so race mode has a measured spread instead of a predicted one.
- **Scope:** `scripts/race_result.py`, `tests/test_race_result.py`.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* for each run of a board in `screenshots/race/race.json`, find each route's trail in each frame (by the route's cells through the screen map) and the frame time when it stopped growing inside its goal; print per route, per run, and the spread.
  2. *True after:* the script reports each route's finish time with its error bar from frame spacing, and says "unread" where a route's trail cannot be followed.
  3. *Miss cases:* trails of neighbouring routes counted for each other; a finish time taken from the burst, which is one celebration for the whole board (#66); runs with no `frame_times` treated as evenly spaced without saying so.
  4. *Reads:* frames and `frames.json` from multi-pad runs already on disk (e.g. `OGIVHBFRK7`'s, s50-t2), `traxgen/trail.py`'s trail finding, `ring_board.STANDARD_SQUARE_SCREEN`.
  5. *Check:* the tests run it on a saved multi-pad run and pin each route's finish frame, and on a synthetic case where two routes' trails touch.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Built the reader, then ran it on saved runs before writing tests. Among saved runs whose course the timing tools can rebuild, I found no multi-pad run with a recorded clock (`tap_time`, `frame_times`). So the multi-pad check is OGIVHBFRK7, timed by file times. The race routes' solo runs (s55 deliver) have recorded clocks, so they check the times.
  - My first rule took the finish from the trail's last new pixels, as `trail.earlier_frames` does. It failed on 4 of the 8 solo runs. The app shows old trail late: under the resting marble until it vanishes, and under a switch's lever until the run ends and the lever resets (4STFJHJMMX: 452 px mid-route, first seen in the frame the stop square ended). So the rule now is: the first frame whose trail already reached within 20 px of where it finally ends.
  - Read on OGIVHBFRK7 (s50-t2, six routes, file times from before.png):
    - run_2 (frames 0.73 s apart): all six finished in frame 1, 2.49 +- 0.51 s. Spread 0.00 +- 1.02 s.
    - run_1 (frames 2 s apart): all six finished in frame 0. Too coarse to say more.
  - Read on the race routes played alone (recorded clock, s from the tap):

    | Route | Trail end | Stop square ended |
    |---|---|---|
    | QVN6YQ45JU | 0.84 +- 0.30 | 5.60 |
    | OA59BR6E6Y | 0.85 +- 0.29 | 5.53 |
    | QNDW55SXSO | 1.03 +- 0.30 | 5.17 |
    | 4STFJHJMMX | 1.37 +- 0.30 | 5.36 |
    | BMI7FRTGAW | 1.40 +- 0.28 | 5.75 |
    | 5RQ7ODFG6K | 1.47 +- 0.29 | 5.50 |
    | G9OI4V4LTT | 1.54 +- 0.31 | 5.86 |
    | YOOHOJH6DS | 2.12 +- 0.37 | 6.77 |

  - I checked three of these by eye on cropped frames (OA59BR6E6Y, 5RQ7ODFG6K, and OGIVHBFRK7's goals). In each, the marble sits at the goal rail's end in the frame the reader names, and vanishes one to three frames later.
- **What changed:** two new files, `scripts/race_result.py` and `tests/test_race_result.py`. Nothing else.
- **Evidence:**
  - `uv run pytest tests/test_race_result.py -n 0 -q`: 18 passed.
  - Full suite, `uv run pytest -q -n 3`: 2063 passed in 197.68 s.
  - `uv run ruff check scripts/race_result.py tests/test_race_result.py`: all checks passed.
  - Mutants, run by hand: stopping the lane at its goal instead of counting on past it fails the past-the-goal test; END_PX 1 failed 6 of the 17 tests then (touching trails, times, resting marble, burst, OGIVHBFRK7 run_2, 5RQ7ODFG6K).
  - `uv run python -m scripts.race_result`: all four boards say "no runs on disk yet" and print the play command; each route's solo time prints above.
  - task_check: `s58-t18: in scope -- 3 files changed since open commit 399ab00, all declared`
- **Decisions made inside the task:**
  1. Trails are split by route geometry, not by following connected trail. Each trail pixel goes to the nearest route's line on screen, and to no route when two are nearly as near (12 px). Connected trails merge where two routes touch. The synthetic test has two trails that touch, and the mask holds them as one piece.
  2. A pixel's frame is the first frame that already shows it as the last frame does. So a sparkle passing over old trail cannot make it look new (#66: on OGIVHBFRK7's run_2, `trail.growth` puts 914 pixels in frames 5 and 6, after every marble stopped).
  3. The finish is where the trail's far end stopped moving, within END_PX = 20 px. Measured: with the marble at rest, trails sat 0 to 15.7 px short of their end. In the frame before rest, 23.1 px or more. A creeping marble can read one frame early, never one late.
  4. The end counts on past the goal along the last stretch. So a marble that rolls on past its goal ends outside it, and reads "outside".
  5. Clock: the recorded clock where there is one. Otherwise file times, from before.png, labelled so. Otherwise frame numbers only. Never even spacing.
  6. The command also reads each route's solo run (race.json's `solo_run`) the same way. race.json's `solo_s` and `predicted_s` are stop-square times, so they cannot be compared with trail times.
  7. Not built: a check that a goal rail caught the marble the right way (#81). Race boards hold checker-VALID routes. Also not built: JSON output.
- **For the record:**
  1. **The stop square is not the run time.** On the eight race routes' solo runs, the marble rests in its goal 0.84 to 2.12 s after the tap. The stop square ends 5.17 to 6.77 s after the tap, which is 4.0 to 4.8 s later. So `piece_timing`'s fit (base 6.00 s) and probe_race's predictions (5.53, 6.05, 6.56 s) mostly measure the wait after the finish. Race mode should be timed by trail. (#45, plan.md *What is true now*.)
  2. **The frame gap limits a race reading.** At 0.55 to 0.75 s between frames, each finish is known to +-0.28 to 0.37 s, and a spread to about +-0.6 s. The solo spreads by trail are race_a 0.51 +- 0.59 s, race_b 0.63 +- 0.59 s, control 1.08 +- 0.67 s. To tell a 0.5 s race from a tie, frames must come faster: `screenrecord` is #45's option.
  3. **OGIVHBFRK7's six marbles finished between the same two frames** (run_2, 0.73 s apart). That fits "separate launch pads release together" (s58-t9's For the record, item 6), to within a frame.
  4. **`trail.earlier_frames` times the marble vanishing or a lever resetting, not the arrival.** On the solo runs: 4STFJHJMMX and QNDW55SXSO return no verdict. Their last growth (456 and 509 px, outside the goal) comes in the frame the stop square ends, when the levers reset; I looked at 4STFJHJMMX's levers, and inferred QNDW55SXSO's. 5RQ7ODFG6K reads finished at frame 4, the vanish, where the marble rested from frame 2. For a verdict this is safe: a hidden-goal course with a switch stays "unverified valid" and never becomes wrongly verified. It is not a time. Not changed here (grader).
- **Friction:** no multi-pad run on disk has a recorded clock, so every pinned multi-pad time is by file times. The first finish rule looked right on OGIVHBFRK7 and broke on the switch routes. Running on real frames before writing tests caught it.
- **Next:** play the four boards and read them:
  `uv run python -m scripts.probe_finish_frames --link --runs 3 POQTWM7PCN H37OZRVUQO 7PZ7G2ISR4 5TL7F4FEKC`
  then `uv run python -m scripts.race_result`. Before playing, record the expected outcome by trail time, not by stop square: on the control, QNDW55SXSO finishes first and YOOHOJH6DS last, about 1 s apart.
