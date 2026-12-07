# s57-t1 — a goal point per (kind, rotation), and the piece-centre map ships

**Status:** STOPPED -- declared outcome (b) failed, so the swap does not ship (library untouched). Question for Colby: the two spiral finishes end where a transparent level hides their goal rail, not because of the rail's rotation. Which next step: (1) the reader refuses a goal drawn under a level (a narrower form of the hidden-goal refusal it has), then redo the swap with one point per cell; or (2) the generator stops placing a goal under a level; or (3) leave the ring-centroid map in place?

**In one paragraph:** I measured where finished trails end at each goal kind and rotation, from 127 labelled runs on disk. For ordinary goal rails, a point per rotation does tighten things: finishes at five of the six rail rotations sit within 5 to 8 px of their point. But it does not fix the case that stopped s56-t1. The two spiral finishes, `AE9JFGXT6M` and `FJ3Q3YSONC`, end on the far side of their goal cell from every other finish at that rotation. Their goal rail sits under the transparent level, and the trail there is too faint to read, so the visible trail stops where the rail begins. With a point per rotation, held out, they read 42.4 and 41.8 px from their goal, and the miss `I4BA3N5V6Y` reads 26.1. The gap goes the wrong way, by 16 px. The plan said to stop if no 5 px gap opened, so I stopped. The library is unchanged. The new measuring script stays, and the scoring script now includes the suite's level and spiral runs, so it shows s56-t1's four flips by itself.

## Open (written before the work)

- **Goal:** Measure, from frames on disk, where the app draws each goal piece (GOAL_RAIL, GOAL_BASIN) at each rotation relative to its cell's piece-centre point; then ship s55-t54's piece-centre map with those per-rotation goal points so one in-goal radius separates every labelled finish from every labelled miss.
- **Scope:** traxgen/ring_board.py,traxgen/trail.py,scripts/score_trail_maps.py,tests/test_score_trail_maps.py,tests/test_ring_board.py,tests/test_trail.py,scripts/measure_goal_points.py,tests/test_measure_goal_points.py,scripts/probe_board_screen.py,tests/test_probe_board_screen.py
- **Budget:** 4 hours, no renders (frames on disk only).
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `trail.py` judges a goal by a point per (kind, rotation) under the piece-centre map; `score_trail_maps.py` scores every labelled run under the old and new reader; the full suite passes with no labelled-set test skipped.
  3. *Miss cases:* a radius chosen that passes the script's 117 runs but fails a suite test the script skips (s56-t1's failure, #93); a goal offset fitted on the same runs it is scored on with no held-out check; a test skipped because frames are missing; a verdict flip unnoticed; a rotation with no measurement given a guessed offset without saying so.
  4. *Reads:* `TKLKNFJGT3`'s ring-board frames and manifest under `screenshots/ring_board/`; `screenshots/trail_cases/s54t7_dataset.json`; `screenshots/height_pieces/cases.json`; `screenshots/deliver/*/deliver.json` and frames; the suite's output with its skip count.
  5. *Check:* the score script's table (finish and miss distance ranges per goal kind, verdict flips counted, the margin between the widest finish and the nearest miss) and the full suite passing with zero skips in the labelled-set tests.
- **Outcomes declared before any live run:** Offline, declared anyway. (a) The 28 split ring-board rails give side-4 rails within ~5 px of the piece-centre point and sides 1 and 2 about 30 px off (s55-t62). (b) With per-rotation goal points, `AE9JFGXT6M` and `FJ3Q3YSONC`'s finish ends fall under 25 px and `I4BA3N5V6Y`'s miss stays over 30, so a gap of at least 5 px opens. (c) No labelled verdict flips. If (b) fails, the gap is the finding and the swap stops.

## Close

- **What happened:**
  1. **Repaired the labelled set first.** 13 of the 29 entries in `screenshots/trail_cases/s54t7_dataset.json` pointed at course files in an old agent scratchpad, which had been emptied on 2026-12-05. So `tests/test_trail.py::test_the_labelled_runs_read_right` crashed with `FileNotFoundError` on this machine, and `score_trail_maps.py` crashed too. Each entry records how its course was built. I rebuilt all 13 from their manifests (`routes.json`, `goal_basin.json`, `two_marbles_run2.json`, `s49_switch_goal.json`, `CURVE.json`), checked each against the entry's sha256 (13 of 13 matched), wrote them to `screenshots/trail_cases/courses/`, and repointed the dataset. That data is gitignored, so this is not in the commit. The old dataset is in the agent scratchpad as `s54t7_dataset.backup.json`.
  2. **Widened the scoring script to the suite's runs** (#93). It now reads the suite's level and spiral sets with the suite's labels, and the suite's label wins over a deliver manifest's. Two manifest labels were stale: s55-t53's `WRHWR4OWJN` and `5G54M37F4X` were judged not finished by trail before s55-t60 and finished by burst; the suite holds them finished. Under the old labels the script reported two false finishes; under the suite's, none. With the wider sources (142 runs, was 117), the script now shows the four flips that s56-t1 only found in the suite.
  3. **Measured goal points two ways** (`scripts/measure_goal_points.py`). Trail-end points: the median offset of finished ends from the piece-centre point, per (kind, rotation). Drawn points: where the goal piece is drawn, from with-goal and without-goal frame pairs. The drawn points are not where marbles stop: at rail rotation 1 the drawn centre is (-3, +14) and finished ends sit at (0, -13), so I scored the trail-end points.
  4. **Scored them held out.** Each run is scored against points fitted without its own ends (leave-one-run-out). The two spiral finishes go to 42 px, the miss to 26 px.
  5. **Looked at the frames.** In both spiral runs the goal rail sits under the transparent level beside the spiral. The trail on the rail under the level shows as a faint pink line, below the reader's change threshold, and only a 40-pixel scrap of it survives, cut off from the main trail. So the visible trail ends at the level's edge, on the near side of the goal cell. This is the same kind of failure as #44 (`E6YBPSFZ9B`, a goal the level hides).
  6. Stopped, as the open declared: library edits none, measuring script kept.
- **What changed:** `scripts/measure_goal_points.py` (new), `tests/test_measure_goal_points.py` (new, 7 tests), `scripts/score_trail_maps.py` (the suite's level and spiral runs as sources, suite labels win, an unreadable course is scored as unread instead of crashing, docstring), this report. `traxgen/trail.py` and `traxgen/ring_board.py` are unchanged.
- **Evidence:**
  - Suite: `1733 passed, 1 deselected in 544.16s`; junit: tests 1733, failures 0, errors 0, skipped 0.
  - Score script, 142 runs: `ring centroid: finished_max 38.9, finished_median 21.35, missed_min 8.4, false_finishes 0`; `piece centre: finished_max 23.2, finished_median 11.5, missed_min 10.5, false_finishes 0`; `verdict flips: [('J3SD8BBGEF', True, False), ('VH7HQDYHX7', True, False), ('AE9JFGXT6M', True, False), ('FJ3Q3YSONC', True, False)]`.
  - Measuring script, 127 readable runs of 142, 151 ends at a goal. Trail-end points under the piece-centre map (finished ends, spread = farthest from the point):

    | kind, rot | ends | point | spread | drawn point |
    |---|---|---|---|---|
    | BASIN 0 | 10 | (-1.7, +1.0) | 16.1 | (-1.0, +0.6) |
    | BASIN 1 | 14 | (+11.3, -4.6) | 31.2 | - |
    | BASIN 3 | 1 | (+0.7, -14.6) | 0.0 | - |
    | BASIN 5 | 1 | (-0.4, -14.4) | 0.0 | - |
    | RAIL 0 | 22 | (-7.3, -3.8) | 41.8 | - |
    | RAIL 1 | 16 | (-0.2, -12.5) | 4.6 | (-3.2, +14.0) |
    | RAIL 2 | 7 | (+13.0, -2.3) | 30.2 | (-7.6, +2.7) |
    | RAIL 3 | 18 | (+15.8, -2.2) | 7.9 | (-9.0, -5.2) |
    | RAIL 4 | 21 | (+3.4, +5.2) | 4.9 | (+3.8, -15.2) |
    | RAIL 5 | 21 | (-12.9, -5.3) | 8.3 | (+5.3, -8.9) |

    Basin rotations 2 and 4 and rail rotation 0's drawn point have no measurement on disk.
  - Separation (each run's farthest judged end; gap = nearest miss minus widest finish):
    - ring centroid, one point per cell: widest finish 38.9 (`NXRDV4EKOK`), nearest miss 49.0 (`8I8EVU4NCU`), **gap +10.1**. This is the reader as it ships.
    - piece centre, one point per cell: widest finish 97.3 (`VH7HQDYHX7`, a level run whose drop hand-off is lost under the new raise), nearest miss 33.7 (`I4BA3N5V6Y`), gap -63.6.
    - piece centre, a point per (kind, rotation), leave-one-run-out: widest finish infinite (`6ZX7WEFRTJ`: basin rotations 3 and 5 have one run each, so held out they have no point), nearest miss 26.1 (`I4BA3N5V6Y`), gap negative.
    - the same, fitted on all runs (not held out): widest finish 105.2 (`J3SD8BBGEF`), nearest miss 26.1, gap -79.2.
  - The three ends s56-t1 could not separate, held out: `AE9JFGXT6M` 42.4, `FJ3Q3YSONC` 41.8 (finishes); `I4BA3N5V6Y` 26.1 (miss; its other four runs 59.3 to 79.6). Declared outcome (b) predicted under 25 and over 30.
  - Next-widest finishes held out, past the spirals and the two level hand-offs: basin rotation 1 at 33.1 and 32.4 (`XIAXO86UJM`, `B92KBMOVAO`), rail rotation 2 at 31.4 (`WRHWR4OWJN`). A basin and a rotation-2 rail take the marble from more than one side, so one point per rotation cannot hold their ends either.
  - `task_check`: `s57-t1: in scope -- 11 files changed since open commit 5801214, all declared` (the count includes s57-t3 to t7's open commits, which sit between the open commit and this branch's base, 07be097). No `TASK-CLOSED` line written: the main session told this task not to edit the ledger, so the close owns it.
- **Declared outcomes:**
  - (a) side-4 rails within ~5 px of the piece-centre point, sides 1 and 2 about 30 px off: **not met as worded**. The ring board's drawn rails (rotation 5, side 4) sit (+5.3, -8.9) on average, and sides 1 and 2 (rotations 2 and 3) at (-7.6, +2.7) and (-9.0, -5.2). s55-t62's numbers were against `STANDARD_SQUARE_SCREEN`, not the piece-centre map. The ring rails also touch inside a ring, so the split is by nearest cell, which blurs them.
  - (b) a gap of at least 5 px: **failed**, -16 px held out.
  - (c) no labelled verdict flips: not tested, since nothing shipped. The script's piece-centre column shows 4 flips with one point per cell.
- **Decisions made inside the task:**
  - Goal points come from where finished trails end, not from where the goal is drawn: the two differ by up to 27 px at one rotation, and the reader judges trail ends.
  - Only finished ends within 60 px of their cell are fitted. Farther ones are pad trails handed to a drop piece, and including them would drag the median.
  - Scored held out (leave-one-run-out), and the fitted-on-all number is shown beside it, labelled.
  - A (kind, rotation) with no measurement counts as infinitely far: the reader would have nothing to put the end in, so it says unmeasured rather than borrowing a neighbour's point.
  - The scoring script's labels: the suite's win over a deliver manifest's, because the manifest's are the reader's own verdict from before s55-t60.
  - Rebuilt the dataset's missing course files from their recorded recipes and checked each by sha256, rather than skipping those entries. A skip would have hidden 13 of 29 labelled runs.
  - Stopped at (b)'s failure, as declared; no library swap attempted.
- **For the record:**
  - `plan.md`, *What is true now*: a goal point per (kind, rotation) does not rescue the piece-centre map (s57-t1). For goal rails at rotations 1, 3, 4 and 5, finished trail ends do sit within 5 to 8 px of a per-rotation point. But the two spiral finishes that stopped s56-t1 end on the far side of their goal from every other finish: their goal rail lies under the transparent level and the trail there is too faint to read. Held out, they read 42 px from their point and the miss `I4BA3N5V6Y` 26 px. Basin rotation 1 and rail rotation 2 spread about 30 px too, because those goals take a marble from more than one side. The ring-centroid map with 45 px stays, and separates every labelled run by 10.1 px.
  - `plan.md`, #44: s57-t1 found the same mechanism on `AE9JFGXT6M` and `FJ3Q3YSONC`: a goal under the transparent level leaves only a faint trail, and the reader sees the trail end at the level's edge. So #44 is one case of a general rule, not a one-off.
  - `plan.md`, order line: step (1) is answered. Its next step is Colby's choice in this report's status line.
  - `observations.md`, #93 re-firing or a new candidate: a labelled set that points at files in an agent's scratchpad breaks when the scratchpad is emptied; 13 of 29 entries did, and the suite test crashed instead of skipping. Keep labelled inputs under `screenshots/`.
  - `observations.md` candidate: a drawn piece's centre is not where a marble stops on it (rail rotation 1: drawn (-3, +14), finished ends (0, -13) from the piece-centre point). A map fitted to drawn pieces locates cells, not finishes.
- **Friction:**
  - The worktree has no `screenshots/`; the symlink from setup worked.
  - Shell heredocs that write a file and run Python in one command were refused as too complex to verify in this worktree; a Write call, then a Bash call, worked (same as s55-t62).
  - The first full-suite output file came out with stray `F` marks in its progress dots and a mangled line, though its summary said all passed. Something in the suite writes to the inherited stdout at another offset. A second run with `--junitxml` confirmed 0 failures and 0 skips; use the junit file as the record when the dots look wrong.
- **Next:** Colby's call (the status line). If he picks (1), a task that refuses a goal drawn under a level's outline, with the two spiral runs and `E6YBPSFZ9B` as its labelled cases, then redoes the piece-centre swap with one point per cell; the two level hand-off runs (`J3SD8BBGEF`, `VH7HQDYHX7`) need the drop column re-derived under the new raise as part of it.
