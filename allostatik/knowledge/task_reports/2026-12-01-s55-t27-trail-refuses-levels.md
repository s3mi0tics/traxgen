# s55-t27 — the trail reader refuses a course with a transparent level, or a height piece

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `trail_layout` raises TrailUnreadableError for a course with any layer above the baseplates (a transparent level: the marble runs under it, s55-t26) and for SPIRAL, DROP, THREE_ENTRANCE_FUNNEL and CANNON. The burst then answers, labelled a guess. CATCH is already refused.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 20 minutes.
- **Done check:**
  1. *Step:* the two refusals.
  2. *True after:*
     - every s55-t26 course whose trail misled is refused;
     - every course judged earlier tonight (deliver, the rail boards, probe_rails, trail cases) is still read;
     - the full suite is green.
  3. *Miss cases:* refusing rails or stackers, which are measured and readable (s55-t10, t11).
  4. *Reads:* the height_pieces courses and the dataset.
  5. *Check:* tests over the s55-t26 courses and the s54-t7 dataset.
- **Outcomes declared before any live run:** none, because there is no live run.
