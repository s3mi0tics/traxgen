# s57-t13 — per-piece run timing from frames on disk (toward race mode)

**Status:** DONE

**In one paragraph:** `scripts/piece_timing.py` fits how long a marble spends in each piece kind. It uses the 26 runs on disk that carry the play-tap clock. The fit treats a run's time as a fixed start-up time, plus a time for each piece the marble passes through, plus a time per rail and per rail cell, and it picks the piece times that make those sums closest to the measured times. On today's data, the honest reading is: a run lasts about 5.5 s from the tap, each rail cell adds about a quarter second (the one clear signal), and the spiral may add about 1.3 s, but loosely. Which other kinds a route uses does not yet show up in the time. Knowing the kinds predicts a held-out run worse (0.50 s error) than knowing only how many pieces and rail cells it has (0.40 s), and both only just beat guessing the average (0.52-0.54 s). The data is too thin for per-piece times yet: 26 runs, almost all 3-piece routes, every course played once, and no funnel or dropping rail among them.

## Open (written before the work)

- **Goal:** Estimate how long a marble spends in each piece kind, from runs on disk whose frames carry `tap_time` and `frame_times` (s55-t59), by fitting run duration against the pieces each route holds.
- **Scope:** scripts/piece_timing.py,tests/test_piece_timing.py
- **Budget:** 3 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `uv run python -m scripts.piece_timing` prints a per-kind time estimate with an uncertainty and the number of runs behind it, plus the fit's residual; tests on synthetic runs recover known per-piece times.
  3. *Miss cases:* durations taken from runs without `tap_time` (frame spacing then sets the clock, s55-t45); a kind's estimate from fewer runs than parameters reported without saying so; rails and height drops left out of the model so their time lands on the pieces beside them; a multi-pad run's duration counted as one route.
  4. *Reads:* `screenshots/deliver/*/played.json`, `deliver.json` and frames' `frames.json`; `scripts/analyze_run_times.py` and the s55-t45, s55-t65 reports; `traxgen/route_search.py` for rebuilding routes.
  5. *Check:* the script's table over the real runs quoted in the report, with run counts per kind and the leave-one-out prediction error of run duration.
- **Outcomes declared before any live run:** none, because there is no live run. Expected from s55-t65: the funnel adds about 3 s and the spiral about 1 s; a curve or cross well under 1 s.

## Close

- **What happened:**
  - *Which runs.* Runs and courses come from `analyze_run_times` (`runs`, `course_index`, the sha256 check), so the two scripts cannot disagree about a run. A run is fitted only if it has the tap clock, ended with a closed bracket, did not stall, has a known course, and finished. "Finished" is the deliver verdict, which is by trail (D117), where one exists, else the burst. That let `QNDW55SXSO` in: its burst said not finished, its trail said finished. `E6YBPSFZ9B` stays out, because its trail says not finished (#44). Duration = play tap to the middle of the bracket where the stop square turns back into the triangle.
  - *Routes.* Each course is walked by `track_graph.check_course`, once per launch-pad side, with each piece rule wrapped so it records the pieces the marble enters, in order. The checker looks at a neighbour before it enters it, so one doorway can be recorded twice. A route never enters a doorway twice (that is a loop, and the checker refuses it), so repeats are dropped. A rail counts when two pieces next to each other on the route sit at its two ends. Its drop is the height difference between those pieces, and a climb is counted separately. A course with two launch pads, or one pad joined on two sides, sends several marbles. The run then ends when the slowest one ends, so such runs are counted and left out, not fitted. None of today's 26 has several marbles.
  - *The fit.* Least squares by Gram-Schmidt, standard library only. A term that is always a fixed mix of other terms in the data cannot be given its own time. The script names the mix and says that term's time is inside theirs, instead of printing a made-up number. Every CATCH sits under a DROP or a SPIRAL, so CATCH is reported as DROP + SPIRAL. A goal ends every route, so the commonest goal (GOAL_RAIL) is folded into the base. Each estimate's +- is one standard error. Leave-one-out: each run is predicted from a fit to the other 25, and that error is printed beside the error from just guessing the other runs' average. A run is not predictable when it is the only one that separates some piece (`IRYLILSQ3C`, the only GOAL_BASIN; `KMP24H7962`, the only DROP with a THREEWAY). A coarse fit prints beside it: base + time per piece of any kind + time per rail cell.
  - *Cross-check.* The 12 fitted estimates and standard errors match `numpy.linalg.lstsq` to 3 decimals (`uv run --with numpy`, a scratchpad script, not shipped). The full design matrix has rank 12 of 16 columns: CATCH, GOAL_RAIL and the two empty rail-height terms are the 4.
- **The table** (`uv run python -m scripts.piece_timing`, main checkout's `screenshots/`, 2026-12-07):

  | term | seconds | +- | runs | courses | note |
  |---|---|---|---|---|---|
  | base | 4.34 | 0.86 | 26 | 26 | tap latency, launch pad, goal, start of the celebration |
  | CANNON | -0.15 | 0.35 | 5 | 5 | |
  | CROSS | 0.51 | 0.28 | 6 | 6 | |
  | CURVE | 0.35 | 0.29 | 7 | 7 | |
  | DROP | 0.53 | 0.62 | 3 | 3 | thin |
  | SPIRAL | 1.34 | 0.77 | 7 | 7 | |
  | SWITCH_LEFT | 0.17 | 0.36 | 4 | 4 | |
  | SWITCH_RIGHT | 0.57 | 0.40 | 4 | 4 | |
  | THREEWAY | 0.65 | 0.50 | 5 | 5 | |
  | CATCH | - | - | 10 | 10 | always DROP + SPIRAL: inside their times |
  | rail | -0.37 | 0.42 | 8 | 8 | per rail; with the next row, a 2-cell rail is ~0.47 s, a 4-cell ~1.3 s |
  | rail cell | 0.42 | 0.13 | 8 | 8 | |
  | rail drop / climb | - | - | 0 | 0 | no run has one |
  | GOAL_BASIN | 0.10 | 0.56 | 1 | 1 | thin: one run; its difference from a goal rail |
  | GOAL_RAIL | - | - | 25 | 25 | in the base |

  - Fit: 12 terms from 26 runs (14 spare); residual rms 0.24 s, about the same as each duration's own +-0.25 s.
  - **Leave-one-out, by piece kind: 24 of 26 predictable; rms error 0.50 s, median 0.35 s. Guessing the others' average: 0.54 s.**
  - Coarse fit: base 6.00 +- 0.60 s, per piece -0.16 +- 0.21 s, per rail cell 0.26 +- 0.06 s; residual 0.36 s. Leave-one-out: 26 of 26; rms 0.40 s, median 0.28 s; average guess 0.52 s.
  - Left out: 171 runs with no tap clock, 8 that never showed the stop square, 1 stalled bracket (`CIK3YV3KM5`), 1 not finished (`E6YBPSFZ9B`), 1 with no known course (`EC5F4HNDRB`), 1 that never ended.
- **What this says, plainly:**
  - Too few runs for most kinds. DROP has 3 courses and GOAL_BASIN 1. SWITCH_LEFT and SWITCH_RIGHT have 4 each, and THREEWAY and CANNON 5. Every +- except the rail cell's is about as big as the estimate itself.
  - The kind fit memorises more than it learns. Its in-sample error (0.24 s) is half its held-out error (0.50 s). The coarse fit, with 3 terms, predicts better. So per-kind times from this data are not ready for race mode.
  - Against s55-t65's expectations: the spiral's 1.34 +- 0.77 s fits "about 1 s". Curve 0.35 and cross 0.51 fit "well under 1 s". The funnel cannot be checked: no run with the tap clock has one. Its four runs (s55-t45) are on file times.
  - Each of the 26 courses was played once, so how much one course varies from run to run is not measured here. s55-t45 saw 0.01-0.22 s on four courses replayed at 0.5 s spacing.
- **What changed:** `scripts/piece_timing.py` (new), `tests/test_piece_timing.py` (new, 14 tests), this report.
- **Evidence:**
  - `uv run pytest tests/test_piece_timing.py -q`: `14 passed in 0.59s`.
  - Full suite: `1805 passed, 1 deselected in 473.02s (0:07:53)`.
  - Ruff on both files: `All checks passed!`
  - `task_check`: `s57-t13: in scope -- 3 files changed since open commit 82b7568, all declared`.
  - The ledger's `TASK-CLOSED` line is left to the orchestrator: this task's brief forbids editing the ledger.
- **Decisions made inside the task:**
  - Runs with several marbles are left out and counted, not fitted as max-over-routes. A max model needs a time per route, and today there is no such run to fit or check it on.
  - "Finished" is the deliver verdict, which is by trail, where one exists, else the burst, so the record's deciding check (D117) decides here too.
  - The route walk wraps the checker's piece rules instead of adding a public route list to `track_graph`. A public list would be cleaner, but it was outside this task's scope. The wrapping relies on one checker habit: it looks at a starter's neighbour before entering it. The test on a built course pins that.
  - A rail's drop and climb are their own terms, with no run behind them yet, so their time cannot land on the pieces beside them later. The level's fall is left inside the drop piece, because a DROP or SPIRAL always falls the same 7.
  - The coarse fit is printed beside the kind fit, because the held-out error is the only fair way to tell whether the kind fit learned anything.
- **For the record:**
  - `plan.md`, *What is true now*: "Per-piece timing has a tool and not yet the data (s57-t13, `scripts.piece_timing`). Over 26 tap-timed runs, a run lasts about 5.5 s from the tap, each rail cell adds 0.26 +- 0.06 s, and a spiral perhaps 1.3 +- 0.8 s. Other kinds do not show yet: per-kind times predict a held-out run to 0.50 s, worse than piece count plus rail cells (0.40 s), against 0.52 s for guessing the average."
  - `plan.md`, a new open question or a note under race mode: "What would make per-piece times measurable? Cheap test: replay already-delivered codes, no new uploads. Pick routes so kinds vary on their own: 1-piece and 5-piece routes, the funnel, rails that drop. Play each 3 times, so run-to-run scatter is measured too. About 30 renders."
  - `environment.md` (s57 tools): `uv run python -m scripts.piece_timing [--runs]` fits run time per piece kind over the tap-timed runs on disk.
- **Friction:** this agent's shell refused a `python -c` with a variable in it and a compound `cd && cat > ...` as "too complex to verify". Scratch scripts went into the scratchpad through the Write tool and ran with `uv run --directory`. No effect on the work.
- **Next:** the replay batch above, if race mode is the next goal. It needs renders, so it is Colby's or the session's call. After it, rerun `scripts.piece_timing` and see whether the kind fit's held-out error drops below the coarse fit's.
