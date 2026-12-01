# s55-t28 — #41: does a rail into a level piece need to fall?

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** answer #41. In s55-t26's rail-fed level tests, the frames show the marble rolling from the raised pad to the piece on the level and **bouncing back**, then the lost-marble flash. That is what a rising rail does (s55-t11). The corpus has rails into level pieces falling 1 or 2 small stackers, never flat. Hypothesis: a piece on a level sits a little above `layer_height` / 0.36, so the "flat" rail rose. Test it: the same rail-fed DROP, SPIRAL and funnel with the pad raised 1 and 2 more.
- **Scope:** `scripts/height_pieces.py`, `tests/test_height_pieces.py`.
- **Budget:** one probe boot, 6 codes.
- **Outcomes declared before any live run:**
  - If the hypothesis holds, the fall-2 tests finish by burst and their frames show the marble not bouncing back.
  - Fall-1: no prediction.
  - If none finishes, the hypothesis is wrong, and the frames are the evidence.
- **Done check:**
  1. *Step:* add the six tests (pad at 7 and 8 small stackers), upload, play, and read the burst and the mid-run frames (the trail reader refuses these pieces since s55-t27).
  2. *True after:* each test has a burst verdict and a look at its frames.
  3. *Miss cases:* the s55-t26 tests' bytes or codes change.
  4. *Reads:* frames and the manifest.
  5. *Check:* bursts from `frames.json`, plus a frame sequence for one test.
