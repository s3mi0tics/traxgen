# s55-t54 — screen maps beyond the standard square, live

**Status:** DONE

**In one paragraph:** s55-t49's three calibration pairs played in one boot (one launcher-in-front first attempt, retried). The fits are tight: lone RMS 0.77 px, pair 0.63, square 0.74. **But the control failed.** The square's fitted map is ((-81.38, 18.64, 1265.44), (-39.17, -60.14, 532.84)), against `STANDARD_SQUARE_SCREEN`'s ((-82.95, 17.67, 1281.57), (-39.73, -60.91, 540.39)). That is about 2% different in scale, and up to 22 px apart at the board's far cells. So the lone and pair maps are not trusted yet. Candidates: the calibration basins' drawn centre is not the ring goals' (piece height or shape), or the framing differs with what the board holds. A tight residual on the wrong reference is the trap this control exists for.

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

## Close

- **Evidence:** codes, each with-goals then bare, for lone, pair and square: P9HZKZF6XO PBIILQ5YXR MYQSFRBTD2 X5AVH679ER HMM9NEIAUX DSDW3PMRCZ . Fits from `uv run python -m scripts.probe_board_screen fit <name> <with> <bare>`:
  - lone: ((-81.34, 18.79, 884.08), (-39.08, -60.20, 557.20)), RMS 0.77 px over 7 of 7.
  - pair: ((-81.37, 18.80, 1087.04), (-39.11, -60.09, 654.52)), RMS 0.63 over 7 of 7.
  - square: ((-81.38, 18.64, 1265.44), (-39.17, -60.14, 532.84)), RMS 0.74 over 6 of 7.
  - Square cells, fitted against the known map, in px: (8,-6) 502/580 vs 512/582; (-6,4) 1828/527 vs 1850/539.
- **Declared outcomes:** the square control within 3 px: **not met** (up to 22 px). Lone and pair RMS under 3 px: met, but meaningless until the control passes.
- **For the record:** `plan.md`: before the trail reader or the search leave the standard square, find why the calibration square differs from D100's map. Cheap test: a calibration course using goal rails like the ring boards, fitted the same way.
- **Next:** the perpetual candidate, live.
