# s55-t9 — pin `probe_trail_cases` to the kinds it was built with

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s55-t8 taught the route search switches and the goal basin, which changed `probe_trail_cases`' two-pad cases. Their bytes no longer match the codes uploaded in s54-t6 and s55-t2. Pin the script's searches to the kinds the s54 search held (STARTER, CURVE, CROSS, GOAL_RAIL), so every case rebuilds byte-identically.
- **Scope:** `scripts/probe_trail_cases.py`, `tests/test_probe_trail_cases.py`.
- **Budget:** 15 minutes, with no renders.
- **Done check:**
  1. *Step:* search with an inventory holding only the s54 kinds; validation still runs against the case's own set.
  2. *True after:* every case's sha256 equals `screenshots/trail_cases/cases.json`'s, and the suite is green.
  3. *Miss cases:* the manifest is rewritten to the new bytes; validation moves to the pinned inventory.
  4. *Reads:* the existing `cases.json`, before any rebuild.
  5. *Check:* a build-only run reuses all 11 codes (the reuse is keyed on sha256), and a test pins the kinds.
- **Outcomes declared before any live run:** none, because there is no live run.
