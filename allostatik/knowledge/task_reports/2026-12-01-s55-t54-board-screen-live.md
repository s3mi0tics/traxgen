# s55-t54 — screen maps beyond the standard square, live

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** play s55-t49's calibration pairs (a lone plate, two plates side by side, and the standard square as control) and fit each board's cell-to-screen map: the first maps beyond the standard square that D100 fitted.
- **Scope:** none. Courses and frames go to gitignored `screenshots/`.
- **Budget:** one boot, six codes.
- **Outcomes declared before any live run:** the square's fitted map matches `STANDARD_SQUARE_SCREEN` within 3 px at every cell (the control); the lone and pair fits have RMS under 3 px.
- **Done check:**
  1. *Step:* build, upload, play, fit.
  2. *True after:* three maps with residuals.
  3. *Miss cases:* a fit accepted with a bad residual; the control failing unnoticed.
  4. *Reads:* `screenshots/board_screen/*.json` and frames.
  5. *Check:* the fit output.
