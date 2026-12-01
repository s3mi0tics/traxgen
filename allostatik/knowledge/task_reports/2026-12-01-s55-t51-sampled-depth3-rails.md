# s55-t51 — depth-3 routes with a rail, picked by `sample_routes`, live

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** the first live use of s55-t41's `sample_routes`: 8 routes with three middle pieces and a rail, which listing could not reach in useful time. They are judged through deliver's own `run` (upload, one boot, trail), driven from a scratch script, because deliver's wiring belongs to s55-t40.
- **Scope:** none. The driver lives in the scratchpad; output goes to gitignored `screenshots/deliver/`.
- **Budget:** one boot.
- **Outcomes declared before any live run:** at least 6 of 8 finish by trail.
- **Done check:**
  1. *Step:* sample, build, `deliver.run`.
  2. *True after:* 8 verdicts.
  3. *Miss cases:* a pick that is not VALID; burst-only counted.
  4. *Reads:* the manifest.
  5. *Check:* the manifest.
