# s58-t8 — #45 piece-timing replay plan

**Status:** DONE

**In one paragraph:** `uv run python -m scripts.piece_timing --plan` picks the courses to replay for #45 and prints the command. It picked 12 courses, 3 plays each, 36 runs, no uploads. Today the fit can separate 12 of its 16 terms. With the replays added, it can separate all 16. The design's smallest singular value is 0.111 and its condition number 18.8. Replaying all 111 candidates would give 0.138 and 15.4, so 12 courses get most of the way. If each run is known to 0.25 s and a run's time is the sum of its pieces' times, the base would be known to 0.21 s (0.65 today) and each piece kind to 0.05 to 0.21 s. The funnel, the drop, the spiral and the catch get their own times for the first time. The picks come from every course on disk known to finish, not only handed-out codes. The handed-out codes alone have no funnel, no 1-piece flat route, no route longer than 3 pieces, and never a catch without a drop or spiral over it. `--handed-out-only` gives that plan instead (numbers below).

## Open (written before the work)
- **Goal:** Pick already-delivered codes so piece kinds vary on their own, and print the exact replay command, so a live batch can measure how long each piece takes (#45; race mode needs it).
- **Scope:** `scripts/piece_timing.py`, `tests/test_piece_timing.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* add `--plan` to `scripts/piece_timing.py`: from every handed-out code on disk with its course, choose about 10 to 12 so each kind's count varies independently of the total piece count, and print the `probe_finish_frames --link ... --runs 3` command.
  2. *True after:* `--plan` prints the codes, why each was chosen, and how well the chosen set separates the kinds (the conditioning of the fit).
  3. *Miss cases:* codes chosen without their course files; a set where two kinds always appear together, so their times cannot be told apart; the funnel left out though it exists.
  4. *Reads:* the deliver manifests under `screenshots/deliver/` and `scripts/piece_timing.py`'s fit.
  5. *Check:* the test pins the selection on a fixture, and the real run prints a set whose kind columns are not collinear.
- **Outcomes declared before any live run:** none here; the replay is a later live task.

## Close

- **What happened:**
  - *The pool.* A course can be picked if its course file is on disk, a saved run of it finished, and no saved run of it missed. "Finished" uses the fit's own rule: the deliver verdict (by trail) where there is one, else the burst. Its route must pass the checker, release one marble and not branch. 111 courses qualify; 47 of them were handed out. Left out: 14 with a run that missed, 12 never seen to finish, 8 the checker does not pass. The counts moved while the task ran (139 to 145 courses on disk), because tonight's live runs were landing.
  - *The picks.* One at a time, the plan adds the course whose time the runs so far predict worst. That grows the information the fit has the most (the sequential D-optimal rule). A course that covers a direction no run covers is taken first. The 26 runs already fitted are the starting point, because the fit after the replay will use them too.
  - *The chosen 12*, in pick order, with why:

    | code | route | why |
    |---|---|---|
    | RDTYHUVNK5 | curve, switch, 2 rails (8 cells) dropping 16 | first rail drop |
    | 7JOAGFVDRQ | funnel into a catch | first funnel |
    | N7CAVOU8HS | cannon, rail climbing 6 | first rail climb |
    | 7OB4EK56X7 | catch under a raised curve, no drop piece | splits catch from drop, spiral, funnel |
    | UT8VEUBQC8 | rail only, 0 pieces | base 0.65 -> 0.40 s |
    | 3K4ONF6FEU | 2 curves, switch, goal basin | goal basin 0.41 -> 0.15 s |
    | 4BNMKP9Q3Z | cross, curve, threeway (handed out) | threeway 0.31 -> 0.17 s |
    | 7CFXI22Y94 | cross, curve, 2 rails dropping 5 | rail 0.29 -> 0.19 s |
    | M3Y4W7F5R4 | drop, catch, rail | drop 0.26 -> 0.20 s |
    | AZDMC4ELTD | curve, 2 switches (handed out) | switch left 0.13 -> 0.10 s |
    | DJKPOAOJBI | 2 curves, 2 flat rails (6 cells) | rail cell 0.07 -> 0.06 s |
    | CM6U8242HX | 5 curves | curve 0.07 -> 0.05 s |

    Routes run from 0 to 5 pieces. None of the 12 has a tap-timed run in the fit yet.
  - *How well each design separates the terms* (columns scaled to unit length; 16 terms):

    | design | courses | runs | rank | smallest sv | condition |
    |---|---|---|---|---|---|
    | runs already fitted | 26 | 26 | 12/16 | 0 | inf |
    | chosen courses | 12 | 12 | 12/16 | 0 | inf |
    | all candidates | 111 | 111 | 16/16 | 0.138 | 15.4 |
    | fitted + chosen x3 | 38 | 62 | 16/16 | 0.111 | 18.8 |
    | fitted + all candidates x3 | 111 | 359 | 16/16 | 0.139 | 15.2 |

    The chosen 12 on their own cannot separate 16 terms (12 courses, 12 directions). They are meant to fill what the fitted runs lack, and together they do.
  - *The handed-out-only plan*, for comparison (`--handed-out-only`, 47 courses): 14 terms, not 16, because no funnel exists and the catch is always a drop plus a spiral. Fitted + chosen x3: smallest sv 0.073, condition 29.1. Base 0.34 s, drop 0.30 s, spiral 0.29 s. Codes: K79A43AGEK 7ZBO4PM4N3 4BNMKP9Q3Z RH3NBOFXRM 7Z7JKZDCTM NKTHN5GQFC B92KBMOVAO YABWZ6MQQL RXRJOZUNO5 F4HQS4QT8Q CIK3YV3KM5 87D6D8WV49.
  - *The replay command* (main checkout, one cold boot, 36 plays):
    `uv run python -m scripts.probe_finish_frames --link --runs 3 RDTYHUVNK5 7JOAGFVDRQ N7CAVOU8HS 7OB4EK56X7 UT8VEUBQC8 3K4ONF6FEU 4BNMKP9Q3Z 7CFXI22Y94 M3Y4W7F5R4 AZDMC4ELTD DJKPOAOJBI CM6U8242HX`
    Its `watch` writes `tap_time` and `frame_times` into every play's frames.json (s55-t59; pinned by `test_probe_finish_frames`). Each play goes to `finish_frames/<code>/run_<k>/`, never over an earlier run. A new test feeds such a folder to `collect` and checks it is timed and matched to its course.
  - *What the +- numbers mean, and don't.* They assume each run is known to 0.25 s and that a run's time is the sum of its pieces' times. s57-t13 found the held-out error (0.50 s) twice the in-sample error (0.24 s). So the real +- will be larger if the sum model is wrong. The 3 plays per course measure run-to-run scatter, which tells the two apart.
- **What changed:** `scripts/piece_timing.py` (`--plan`, `--count`, `--plays`, `--handed-out-only`; +353 -8 lines), `tests/test_piece_timing.py` (8 new tests, 22 in all), this report.
- **Evidence:**
  - `uv run pytest tests/test_piece_timing.py -n 0 -q`: `22 passed in 1.01s`.
  - Full suite, `uv run pytest -q -n 3`: `1926 passed in 246.86s (0:04:06)`.
  - `uv run ruff check scripts/piece_timing.py tests/test_piece_timing.py`: `All checks passed!`
  - `task_check`: `s58-t8: in scope -- 3 files changed since open commit 127e39d, all declared`.
  - The tables above are from `uv run python -m scripts.piece_timing --plan` on the main checkout's `screenshots/`, 2026-12-07; it runs in about 1 s.
- **Decisions made inside the task:**
  - The pool is every course known to finish, not only handed-out codes. The brief's reason for handed-out codes was "so every replay is a course already known to finish", and every pick meets that. The handed-out pool cannot time the funnel, the piece race mode most needs, and lacks the 1-piece and 5-piece routes the brief asked for. `--handed-out-only` keeps the brief's literal pool one flag away.
  - The picking rule is sequential D-optimal (each pick the worst-predicted course), not a hand rule. It favours short and long routes, the funnel and dropping rails because those are what the fit lacks, which the fixture test pins.
  - Conditioning is reported with each design's columns scaled to unit length. That makes the numbers unit-free, so a 12-course and a 111-course design compare.
  - The plan's terms are the ones the whole pool can separate. A goal ends every route, so the goal rail folds into the base, as in the fit.
  - Ties go to handed-out codes, then code order.
  - Linear algebra is stdlib: a Jacobi eigen solver, since numpy is not a dependency. Its eigenvalues, and the expected +- against the textbook line fit, are tested.
  - I wrote the code myself rather than through a subagent: one file, and a nested agent worktree would show up in `task_check`.
- **For the record:**
  - `plan.md`, #45: "s58-t8: `scripts.piece_timing --plan` picks the replay: 12 courses x 3 plays from 111 known to finish. With it, the fit separates all 16 terms (12 today); expected +- 0.05-0.21 s per kind and 0.21 s for the base, if each run is known to 0.25 s and times add. The handed-out codes alone cannot time the funnel or split the catch from the drop and spiral."
  - `environment.md`, s57 tools line for `piece_timing`: add `--plan [--count N] [--plays N] [--handed-out-only]`.
  - A replayed run is judged by its burst, not its trail: `finish_frames/` has no deliver.json beside it. A burst miss (s52-t20's coloured celebration) would drop a good run from the fit. The 3 plays per course give slack.
- **Friction:** this worktree's first `uv run` built its own `.venv` (gitignored, harmless). The shared scratchpad held another session's `explore2.py`, which replaced mine mid-task; nothing depended on it after its first run. Data on disk changed while the task ran.
- **Next:** the live replay, a separate task on the main checkout. Proposed outcomes to declare before it runs (#53): all 36 plays finish, since every course has; the funnel course `7JOAGFVDRQ` runs about 3 s longer than a typical finished run (s55-t45: funnel runs about 7.8 s from the first frame, all finished runs 4.8 s); the 5-curve `CM6U8242HX` runs longer than the rail-only `UT8VEUBQC8`. Time: a guess of about a minute a play with the menu reset and link load, so 35 to 45 minutes. Then rerun `uv run python -m scripts.piece_timing` and see whether the by-kind leave-one-out error drops below the coarse fit's.
