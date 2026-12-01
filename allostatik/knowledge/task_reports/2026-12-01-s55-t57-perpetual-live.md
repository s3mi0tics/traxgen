# s55-t57 — the perpetual candidate, live: does the app's cannon fire every lap?

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** play s55-t50's loop candidate (`screenshots/perpetual/candidate.course`). A launch pad feeds a THREEWAY; then a cannon climbs 6, two rails fall back, and the loop returns to the cannon. The probe captures for up to 60 s.
- **Scope:** none.
- **Budget:** one boot.
- **Outcomes declared before any live run** (s55-t50's doc):
  - **cycles:** `settled: false` at 60 s, the trail going round the loop;
  - **one lap:** the marble is held at the cannon;
  - **lost:** the marble leaves the track, with the red hexagon where it stops.

  No prediction among the three.
- **Done check:**
  1. *Step:* upload, play, look at the frames.
  2. *True after:* one of the three outcomes, with its frames.
  3. *Miss cases:* a failed load read as an outcome.
  4. *Reads:* frames.json and frames.
  5. *Check:* frames.
