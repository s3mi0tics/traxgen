# s55-t66 — the goal-rail calibration square, live (s55-t62's control)

**Status:** DONE

**In one paragraph:** **declared outcome 1 holds: `STANDARD_SQUARE_SCREEN` is off, and the basin map's shape is right.** The goal-rail calibration square's map R is ((-81.58, 18.56, 1279.92), (-39.10, -60.05, 530.55)), RMS 1.13 px over 6 cells. After removing the mean offset, R is within 1.0 px of s55-t54's basin map at every calibration cell (offset (+14.4, -2.3)), and up to 7.4 px from `STANDARD_SQUARE_SCREEN` (offset (-1.2, -9.3)). So the old map, fitted to ring centroids in s46-t3, carries a translation and a small shape error. With s55-t62's finding that real trail ends agree with the basin map, a piece-centre map should replace it; `trail.IN_GOAL_PX` (45) has been absorbing the bias.

## Open (written before the work)

- **Goal:** render s55-t62's goal-rail square (`HFRH9AY2HU`) and its bare twin (`GXY4WJCA7D`), fit its map R, and compare it with s55-t54's basin map T54 and with `STANDARD_SQUARE_SCREEN`.
- **Scope:** none.
- **Budget:** one boot.
- **Outcomes declared before any live run** (s55-t62's report):
  1. R has T54's shape (every cell within 4 px after removing the mean offset): the basin map's geometry is right, and STANDARD_SQUARE_SCREEN carries a ring-centroid translation.
  2. R has STANDARD_SQUARE_SCREEN's shape: the basin's drawn centre moves with position.
  3. R matches neither: the framing depends on the board's contents.
- **Done check:**
  1. *Step:* play, then fit.
  2. *True after:* one of the three outcomes.
  3. *Miss cases:* a bad residual accepted.
  4. *Reads:* frames and the fit.
  5. *Check:* the comparison numbers.

## Close

- **Evidence:** `HFRH9AY2HU` (rails) and `GXY4WJCA7D` (bare), one boot, both loaded on the first attempt. Fit: `uv run python -m scripts.probe_board_screen fit square-rail screenshots/finish_frames/HFRH9AY2HU screenshots/finish_frames/GXY4WJCA7D`. Comparison over the 7 calibration cells, offset removed: against T54, max 1.0 px; against SSS, max 7.4 px.
- **Declared outcome:** 1, the basin map's geometry.
- **For the record:**
  - `plan.md`: replace `STANDARD_SQUARE_SCREEN` with a piece-centre map (the basin and rail fits agree), then re-check `IN_GOAL_PX` and the dataset tests against it. The lone and pair maps (s55-t54) then become usable, since their method is validated.
  - A D100 amendment, once done.
