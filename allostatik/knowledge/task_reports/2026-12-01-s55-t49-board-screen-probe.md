# s55-t49 — Boards beyond the standard square: a probe that fits a cell-to-screen map for another plate arrangement.

**Status:** OPEN

**In one paragraph:** _written at close_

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
