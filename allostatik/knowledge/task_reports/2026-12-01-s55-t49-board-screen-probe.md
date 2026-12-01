# s55-t49 — Boards beyond the standard square: a probe that fits a cell-to-screen map for another plate arrangement.

**Status:** DONE

**In one paragraph:** `scripts/probe_board_screen.py` builds a calibration pair for any plate arrangement -- GOAL_BASINs on seven well-spread buildable cells plus a STARTER anchor, and the anchor-only twin -- and fits the cell-to-screen map from the two renders' `before.png` frames. Offline, the fitter recovers `STANDARD_SQUARE_SCREEN` from the real curve ring board frames to within 0.02 px at every ring, and recovers known maps from drawn frames, with basins hidden. No render was run: the three calibration pairs (lone, pair, square) are ready for the main session to upload and play.

## Open (written before the work)

- **Goal:** A builder for a calibration course on a given plate arrangement (goal pieces at known cells) and a fitter that reads its render into a screen map like `STANDARD_SQUARE_SCREEN`, so the trail reader and `under_toolbar` can extend later. The main session renders. Second wave of parallel tasks after Colby's "use it all"; own worktree, disjoint scope.
- **Scope:** scripts/probe_board_screen.py, tests/test_probe_board_screen.py.
- **Budget:** 60 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* A tested builder and fitter; the fitter reproduces `STANDARD_SQUARE_SCREEN` from a saved standard-square frame.
  3. *Miss cases:* a claim without its evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none by the agent.

## Close

- **What happened:** read `ring_board.py`, `read_ring_board.py`, `plates.py`, `layout.py` and `probe_goal_basin.py`. Built the probe, reusing `read_ring_board`'s frame diff, grouping and affine fit; added a pairing search that allows fewer pixel groups than cells (a basin under the toolbar shows nothing), and an optional refit without the worst-fitting group. Validated on real frames and on drawn ones.
- **What changed:** `scripts/probe_board_screen.py`, `tests/test_probe_board_screen.py` (12 tests), this report.
- **Evidence:**
  - Real frames: `fit(TKLKNFJGT3/before.png, 5H5NQ7HT7D/run_1/before.png, ring centres, gap=8, drop=1)` gives `((-82.95, 17.67, 1281.57), (-39.73, -59.91, 540.39))`, RMS 1.21 px over 5 of 6 rings, at most 0.02 px from `STANDARD_SQUARE_SCREEN` at every ring. Without the drop: RMS 12.9 px, up to 29 px off, from the ring half under the toolbar (as s46-t3 found).
  - `task_check`: `s55-t49: in scope -- 3 files changed since open commit 2570908, all declared`.
  - Suite (worktree): `1564 passed, 54 skipped, 1 deselected in 291.95s`; this file's 12 tests pass with `TRAXGEN_SCREENSHOT_DIR` set (the real-frames one skips without it). ruff check and format clean on both files.
- **Decisions made inside the task:**
  - GOAL_BASIN at rotation 0 as the calibration piece, as briefed: one piece per cell, so one pixel group per cell.
  - Basins at least 2 apart (one empty cell between): 3 apart fits only 4 or fewer on a lone plate.
  - Every course carries a STARTER anchor at least 2 from any basin, so the bare twin is never an empty board that the load check could take for the build tutorial (D102). Neither course has a valid route; both are for `before.png` only.
  - Cell sets are chosen so no relabelling of them fits an affine map within 0.5 cell steps (`pairing_margin`): a symmetric set would let a wrong pairing fit as well as the right one. Lone 0.63, pair 1.0, square 0.52.
  - The map is fitted to each group's centre, which is the drawn piece's centre, a little above the cell floor -- the same convention `STANDARD_SQUARE_SCREEN` was fitted under, so the maps compare.
- **For the record:**
  - `knowledge/environment.md` tools: `uv run python -m scripts.probe_board_screen build --plates lone|pair|square|"y,x;y,x" [--build-only]` writes `screenshots/board_screen/<name>{,-bare}.course` and `<name>.json` (codes when uploaded); `fit <name> <with_frames_dir> <bare_frames_dir> [--drop 1]` prints the map.
  - The top-level `screenshots/finish_frames/5H5NQ7HT7D/before.png` is the build tutorial (#68), so `read_ring_board`'s default `without_dir` (`FRAME_DIR / code`) reads a frame with no board on it; the goal-less board's real frames are in `run_1` and `run_2`. Worth checking before `read_ring_board` is trusted again.
  - On the standard square, one of the seven calibration cells, (1258, 940) on screen, is under the toolbar: the fit uses six there.
- **Friction:** the worktree has no `screenshots/`, and `DEFAULT_SCREENSHOT_DIR` resolves inside the worktree, so the real-frames test skips there; it reads `TRAXGEN_SCREENSHOT_DIR` when set, and runs unaided in the main checkout.
- **Next:** the main session uploads the three pairs (`build --plates lone`, `pair`, `square`), plays each code with `probe_finish_frames --link`, and runs `fit`. The square pair is the live check: its map should match `STANDARD_SQUARE_SCREEN`. Then a lone or pair map can go beside it in `ring_board.py`, so `under_toolbar` and the trail reader extend past the square.
