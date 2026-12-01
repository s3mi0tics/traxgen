# s55-t66 — the goal-rail calibration square, live (s55-t62's control)

**Status:** OPEN

**In one paragraph:** _written at close_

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
