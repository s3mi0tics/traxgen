# s58-t9 — race-mode candidates, offline half

**Status:** DONE

**In one paragraph:** Four boards are built, checked and uploaded: three race boards and one control. Each board has three launch pads, each feeding its own route into its own goal. All but one route were already played alone in s55, at the same cells, so each has a measured time beside its prediction. On every race board the three routes have the same piece count and rail cells, so the timing fit predicts them equal, while their piece kinds differ. The control is a staircase of 0, 2 and 4 rail cells, predicted to spread about 1 second. The checker cannot judge a board with three pads, so each route was checked alone and in place, and the routes sit at least two empty cells apart. Codes: race_a `POQTWM7PCN`, race_b `H37OZRVUQO`, race_rails `7PZ7G2ISR4`, control `5TL7F4FEKC`.

## Open (written before the work)
- **Goal:** Build boards with three launch pads, each feeding its own measured route into its own goal, with predicted run times close together, so a live run can see whether three marbles finish about together (vision.md, race mode).
- **Scope:** `scripts/probe_race.py`, `tests/test_probe_race.py`.
- **Budget:** 90 minutes; uploads allowed (at most 8), no renders.
- **Done check:**
  1. *Step:* from the search's VALID routes on the standard square, pick three that share no cell and no neighbouring doorway, place them on one board, predict each route's run time from `scripts/piece_timing.py`'s fit (piece count and rail cells), and write the boards, a manifest and their sha256 under `screenshots/race/`.
  2. *True after:* at least three candidate boards exist, each with three routes whose predicted times differ by at most 0.5 s, each route checked on its own and the board checked as a whole where the checker can.
  3. *Miss cases:* two routes touching, so one marble can enter another's route; a board the app would draw empty (#43); predicted times copied without the model that made them; the checker's verdict on the whole board not reported.
  4. *Reads:* the manifest, the course files, `check_course` on each route alone and on the board.
  5. *Check:* the tests rebuild each board to its sha256 and confirm no cell or doorway is shared; the manifest lists each route's predicted time and verdict.
- **Outcomes declared before any live run:** none here; the live half is a later task.

## Close

- **What happened:**
  - `scripts/probe_race.py` builds four boards from pinned routes, checks them, predicts each route's time, writes `screenshots/race/<board>.course` and `screenshots/race/race.json`, and uploads with `--upload`. 4 uploads.
  - The boards (predicted = the coarse fit; solo = the route's own time when played alone in s55):

    | Board | Code | Routes (middle pieces, rail cells) | Predicted s | By kind s | Solo s |
    |---|---|---|---|---|---|
    | race_a | `POQTWM7PCN` | 4STFJHJMMX (threeway, 2 left switches, 0); OA59BR6E6Y (3 curves, 0); QNDW55SXSO (2 right switches, cannon, 0) | 5.53, 5.53, 5.53 | 5.32, 5.38, 5.33 | 5.36, 5.53, 5.17 |
    | race_b | `H37OZRVUQO` | 4STFJHJMMX (as above); 5RQ7ODFG6K (3 crosses, 0); QVN6YQ45JU (3 curves, 0) | 5.53 x3 | 5.32, 5.86, 5.38 | 5.36, 5.50, 5.60 |
    | race_rails | `7PZ7G2ISR4` | BMI7FRTGAW (2 curves, right switch, 2); G9OI4V4LTT (3 curves, 2); UKSE_moved (2 left switches, threeway, 2) | 6.05 x3 | 6.06, 5.84, 5.78 | 5.75, 5.86, twin 5.72 |
    | control | `5TL7F4FEKC` | QNDW55SXSO (0); BMI7FRTGAW (2); YOOHOJH6DS (2 right switches, cannon, 4) | 5.53, 6.05, 6.56 | 5.33, 6.06, 6.62 | 5.17, 5.75, 6.77 |

  - The coarse fit, refitted from the 26 timed runs on disk: base 6.00 +- 0.60 s, piece -0.16 +- 0.21 s, rail cell 0.26 +- 0.06 s. Leave-one-out error 0.40 s (by kind 0.50 s; guessing the mean 0.52 s). The manifest carries these beside every prediction.
- **What changed:** two new files, `scripts/probe_race.py` and `tests/test_probe_race.py`. Nothing else in the repo.
- **Evidence:**
  - `uv run pytest tests/test_probe_race.py -n 0 -q`: 13 passed.
  - Full suite, `uv run pytest -q -n 3`: 1946 passed in 179.72 s.
  - `uv run ruff check scripts/probe_race.py tests/test_probe_race.py`: all checks passed.
  - `uv run python -m scripts.probe_race`: every route VALID alone and in place, walking only its own tiles; spacing 5, 3, 3, 4; whole board UNMEASURED ("3 starters; measured with one") on all four; validator errors only INVENTORY_BUDGET_TILES. A rerun kept all four codes.
  - Every pinned played route rebuilds alone to the sha256 its deliver manifest recorded (8 of 8).
  - `analyze_run_times.course_index` finds all four codes in `race/race.json`, so the timing tools can read the live runs.
  - Three mutations, run by hand: keeping every pad in place fails all four boards; dropping later routes' rails fails the two rail boards; moving one route one step from another fails only on spacing (see Decisions, 3).
  - task_check: `s58-t9: in scope -- 3 files changed since open commit 552f7b5, all declared`
- **Decisions made inside the task:**
  1. Use routes already played alone, at the cells they were played on. Each one then carries a measured time beside the model's. They were picked from the 16 timed s55 deliver routes that use no level.
  2. On race boards, give the three routes the same piece count and rail cells. The coarse fit then predicts a spread of 0 whatever its coefficients, so the boards stay race boards as the fit is refitted. Their kinds differ, so the run tests whether kinds matter.
  3. Keep routes apart two ways. The in-place check (other pads removed) proves each marble walks only its own tiles under the checker. A mutation showed it cannot see two routes one step apart, since the checker models no contact there. So routes also stay at least 3 steps apart, counting cells under rails.
  4. No three timed 2-cell-rail routes sit far enough apart. So race_rails uses UKSENOVLFP's shape moved by (6, 0) to pad (4, 2), checked VALID and trail-readable there. Its twin's 5.72 s stands beside it.
  5. Control: QNDW55SXSO and YOOHOJH6DS hold the same kinds, so the gap between them is the 4-cell rail out of the pad; BMI7FRTGAW sits between them.
  6. No level routes. Their goals can be drawn under the level, and the earlier-frames reader that handles hidden goals reads one pad only.
  7. `race.json` keeps its rows under `rows`, so `course_index` finds the courses by code. A rerun keeps codes for unchanged bytes and never re-uploads.
- **For the record:**
  1. Race mode is app-only on Colby's palette. One PRO Vertical Starter-Set has 1 launch pad and 1 goal rail; a three-route board needs three of each (validator: INVENTORY_BUDGET_TILES). Same position as perpetual (D133). Whether race mode targets the app or the palette grows is Colby's call.
  2. The checker refuses any course with more than one launch pad ("N starters; measured with one"). D106 says each pad's marbles run their own routes, so walking each pad in turn would let it judge race boards. Until then, probe_race's in-place check stands in.
  3. The race tolerance (0.5 s) is inside the timing model's own error (leave-one-out 0.40 s). The control's predicted 1.03 s spread is the board that can show whether the model predicts anything. The predictions for played routes are in-sample: each route's own solo run is one of the 26 the fits used.
  4. Solo times are one run each, and run-to-run physics varies (#23). Routes of the same kinds and shape already differ: 3 crosses 5.50 and 5.81 s; S5QIO5LLHF 6.67 s against 5.72 to 5.86 s for other 2-cell-rail routes.
  5. piece_timing leaves out runs with several marbles, since the stop square ends with the slowest. The live half needs one finish time per marble: the frame where each pad's trail stops growing in its goal (`trail.growth`). At about 0.55 s between frames, that resolves gaps of about half a second, the same size as the race gaps predicted here.
  6. D106's board (`OGIVHBFRK7`) had three pads, and all six marbles were level in one frame. So separate pads also release together, to within a frame. Worth stating in D106 if the race run agrees.
- **Friction:** a full route search with rails, filtered for a far partner, ran over 5 minutes twice and was stopped. Moving a measured shape and checking it took seconds.
- **Next:** the live half. Play the four codes with frames and times kept: `uv run python -m scripts.probe_finish_frames --link --runs 3 POQTWM7PCN H37OZRVUQO 7PZ7G2ISR4 5TL7F4FEKC`. Read each marble's finish frame from its trail's growth. Proposed outcomes to declare before that run: every trail ends in its goal on all four boards; on the control, the marbles finish in the order QNDW55SXSO, BMI7FRTGAW, YOOHOJH6DS, the last at least 0.5 s after the first; on the race boards, every marble finishes within 0.5 s of the others if the timing model holds, and on race_b the crosses finish last if the per-kind fit holds.
