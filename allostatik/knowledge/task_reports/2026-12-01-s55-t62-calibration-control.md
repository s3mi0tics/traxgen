# s55-t62 — Why the calibration square's fitted map is 2% off D100's (s55-t54).

**Status:** DONE

**In one paragraph:** The 2% is mostly not scale. It is where `STANDARD_SQUARE_SCREEN`'s points sit. D100's map was fitted to whole rings of five goals, each placed at its centre cell. A ring has no goal on the launch pad's side, so the map points at a ring's centroid. That is about 18 px right of and below where a piece on the cell is drawn. Real trail ends agree with the basin map: in basins and in goal rails they sit on average about (+2, -3) px from t54's map, and about (-14, -11) px from `STANDARD_SQUARE_SCREEN`. The goal rails on the ring board itself sit (-17.7, -7.5) px from it on average. The trail reader has read correctly because its 45 px goal radius absorbs the offset. Shifting `STANDARD_SQUARE_SCREEN` by (-16.6, -7.9) brings it within 4.5 px of the basin map at the median cell (9.5 px at worst). What is left is about 1 px per cell step in the linear part, which the data on disk cannot settle. `--goal-kind GOAL_RAIL` now builds the control square: the same cells, every rail at the ring boards' side-4 rotation. It is uploaded as `HFRH9AY2HU` (bare twin `GXY4WJCA7D`), with what each render outcome would mean stated before the run.

## Open (written before the work)

- **Goal:** A calibration course using GOAL_RAILs like the ring boards D100 was fitted on, so the main session can render it and see which reference is off.
- **Scope:** scripts/probe_board_screen.py, tests/test_probe_board_screen.py.
- **Budget:** 40 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* A `--goal-kind` option (GOAL_RAIL or GOAL_BASIN) and a stated hypothesis for the 2%, with what each render outcome would mean.
  3. *Miss cases:* a claim without evidence; a file outside scope touched; for live runs, a burst-only finish counted.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:** Checked hypothesis (a) offline against three kinds of evidence already on disk, then built the goal-rail control and uploaded it.
  1. **Where marbles stop.** I re-read every finished run in `screenshots/deliver/*` whose pieces the trail reader knows: 39 trail ends, 14 in basins and 25 in goal rails. Each was compared with both maps. Measured from `STANDARD_SQUARE_SCREEN`, the ends sit on average **(-13.6, -10.7) px** off in basins and **(-15.3, -11.3)** in rails. Measured from t54's basin map, they sit **(+2.2, -3.1)** and **(+1.3, -3.8)**. Median distance in basins: 24.9 px from `STANDARD_SQUARE_SCREEN`, 15.0 from t54's map. In rails: 20.1 against 11.8. So real trails agree with the basin map, not with D100's map.
  2. **Where the ring board's own goal rails are drawn.** Each ring of `TKLKNFJGT3` was split into its separate goal rails (28 of them). Each rail's pixel centre was then compared with `STANDARD_SQUARE_SCREEN`'s point for that rail's cell. The rails sit on average **(-17.7, -7.5) px** from it. By side: side 4 sits at (+0.7 to +4.5, -5.7 to -7.8); sides 1 and 2 sit near -30 px across.
  3. **Why.** s46-t3 fitted `STANDARD_SQUARE_SCREEN` to each ring's group as a whole, and placed each group at its ring's *centre cell*. A ring has goals on five sides; side 5 holds the launch pad, and the launch pad is in both frames, so it is not in the diff. The average of five neighbours is the centre minus one fifth of the side-5 step. On screen that is `(+16.6, +7.9)` px. Over a ring's own five sides (ring (-5,4), every side visible), the rails' drawn offsets average (-18.8, -8.6), so the two nearly cancel, leaving (-2.2, -0.7). So a ring's pixels do centre on its cell, while each piece sits about 18 px up and to the left of the map's point. **`STANDARD_SQUARE_SCREEN` gives a ring's centroid, not a piece's centre.** Shift it by (-16.6, -7.9) and it comes within 4.5 px of t54's basin map at the median cell (9.5 px at worst), against 24.7 px unshifted.
  4. **Scale is not the story.** The two maps' determinants differ by 0.4% (75.31 against 75.00 px per cell), not 2%. The "2%" was the first coefficient alone (-82.95 against -81.38). The rest of the gap is a linear-part difference of about 1 px per cell step. It is not settled: with an offset per kind and rotation allowed, the rail trail ends fit the T54 linear part at 3.2 px RMS and the SSS linear part at 4.2, against 2.9 with the linear part free. The ring rails fit them at 2.5 and 2.7. Both maps are close; the control render decides.
  5. **(b), framing that depends on the board's contents, is not needed** to explain the translation. It is not ruled out for that last 1 px per step.
  6. Built `--goal-kind {GOAL_BASIN,GOAL_RAIL}`. Every rail goes at rotation 5 (`goal_rotation_for(4)`), the side whose drawn pixels sit nearest the map's point. The control has the same cells and anchor as the basin square. Uploaded it.
- **What changed:** `scripts/probe_board_screen.py` (`--goal-kind`, `GOAL_KINDS`, `RAIL_SIDE`, `RAIL_ROTATION`; `Calibration` and the manifest carry `goal_kind` and `goal_rotation`; the docstring no longer says the two maps mean the same thing), `tests/test_probe_board_screen.py` (2 new tests), this report.
- **Evidence:**
  - Codes to play: **`HFRH9AY2HU`** (seven goal rails at rotation 5) and **`GXY4WJCA7D`** (the bare twin; manifest `screenshots/board_screen/square-rail.json`). The bare twin differs from `DSDW3PMRCZ` only in its title, so `DSDW3PMRCZ`'s frames could stand in for it. Then run `uv run python -m scripts.probe_board_screen fit square-rail <HFRH9AY2HU frames> <GXY4WJCA7D frames>`.
  - Analysis scripts (scratch, not committed): `t62_ends.py` and `t62_fit.py` in the agent scratchpad. Their numbers are quoted above.
  - Tests: full suite in the worktree: `1642 passed, 59 skipped, 1 deselected in 318.68s`; this file's 14 tests pass with `TRAXGEN_SCREENSHOT_DIR` pointed at the main checkout; ruff check and format clean on both files.
  - `task_check`: `s55-t62: OUT OF SCOPE -- 2 of 6 changed files are not this task's: tests/test_trail.py, traxgen/trail.py`. Those two come from the s55-t60 merge (`a3dbf6b`), which sits between t62's open commit `2998798` and the base this task was told to start from (`2e50209`). `git diff --stat 2e50209` shows this task's own changes: only the two declared files and this report. The check should pass on merge, once the merge base includes t60.
- **Outcomes declared before the control is played.** Call the rail fit R and the basin fit T54. Compare at the seven cells, after removing R−T54's mean offset:
  1. **R's shape matches T54's (every cell within 4 px), and R sits about (+18, 0) px from T54.** The predicted mean is (+18.4, +0.1). Then the basin square was right about shape. `STANDARD_SQUARE_SCREEN` carries a translation bias of about 18 px from the ring-centroid convention, plus about 1 px per step in its linear part from fitting five clustered rings. Next: build a piece-centre map from the two squares and re-check `trail.IN_GOAL_PX` (45) against labelled ends. Today's ends sit 10-37 px from the old map's points, and the 45 px radius is what has been absorbing the bias.
  2. **R's shape matches `STANDARD_SQUARE_SCREEN`.** The rail-minus-basin offset then grows across the board as SSS+(3,-7)−T54 does, from +11 px at (2,5) and (5,0) to +26 px at (-1,-6). Each rail cell also sits within 4 px of SSS+(3.0,-6.9). Then the basin square's shape differs because of the basin piece, its drawn centre moving with position: hypothesis (a) for scale. The ring map's linear part stands, and only its translation needs the shift.
  3. **R's shape matches neither (more than 1 px per step off both).** Same plates, same anchor, same cells: only the pieces changed. So the camera framing depends on what the board holds (b). Every map would then be per-course, and the trail reader's fixed map would need a per-course check.
- **Decisions made inside the task:**
  - Every rail goes at one rotation (5), not one rotation per cell. A single rotation shifts every rail the same way, which moves only the fit's translation and keeps the linear part comparable.
  - Rotation 5 (side 4) because its drawn pixels sit nearest the cell point on the ring board.
  - Same cells and anchor as the basin square, so the pieces are the only difference.
  - A wrong `goal_kind` raises `ValueError`.
  - The build name gets `-rail` by default.
- **For the record:**
  - `plan.md`, *What is true now*: `ring_board.STANDARD_SQUARE_SCREEN` maps a cell to where a ring of five goals around it centres. A piece on that cell is drawn about 18 px up and left of that point (D100's s46-t3 fit). Trail ends in goals agree with s55-t54's basin map to within about 4 px on average, and sit about 14 px left and 11 px up of `STANDARD_SQUARE_SCREEN`. `trail.IN_GOAL_PX` (45) has been absorbing the bias.
  - `plan.md` open question: does the control `HFRH9AY2HU` / `GXY4WJCA7D` give outcome 1, 2 or 3 above?
  - Noticed: basin trail ends depend on the basin's rotation. Rotation 0 ends sit about (-14, -7) from T54, rotation 1 about (+15 to +23, -1 to -3), roughly 30 px apart. So a basin at rotation 1 is not centred on the same point. Calibration squares use rotation 0.
  - Noticed (a broken window): t54's report quotes `STANDARD_SQUARE_SCREEN`'s (1,1) term as -60.91. The constant is -59.91. Its 22 px figure was computed from the real constant.
- **Friction:** The worktree has no `screenshots/`, so the upload went through a scratch script that points `OUT_DIR` at the main checkout's. A shell heredoc that writes files and runs python in one command was refused as "too complex to verify"; separate Write and Bash calls worked.
- **Next:** the main session plays `HFRH9AY2HU` and `GXY4WJCA7D` (or reuses `DSDW3PMRCZ`), runs `fit square-rail`, and reads which outcome it is. Until then, no lone or pair map is trusted, and `STANDARD_SQUARE_SCREEN` stays as it is: the trail reader reads correctly through it.
