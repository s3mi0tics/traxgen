# s55-t60 — the level trail rule's false misses on spiral courses

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s55-t53 found two false misses, both SPIRAL courses (`WRHWR4OWJN`, `5G54M37F4X`). The reader saw a second trail, owned by the pad, ending 110-122 px from the goal: very likely the spiral's own descent, drawn beside the level. Fix it so those two read finished, with no false finish anywhere and every other label unchanged.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`.
- **Budget:** 40 minutes, no renders.
- **Done check:**
  1. *Step:* treat the trail drawn by a drop piece's descent as part of the handoff, not a route end.
  2. *True after:* both s55-t53 spiral runs read finished. s55-t40's level table and the s54-t7 dataset are unchanged. The three bounce courses still read not finished or unread.
  3. *Miss cases:* a constant fitted to the two runs; any false finish.
  4. *Reads:* the frames under `screenshots/deliver/20261201-055747/`.
  5. *Check:* tests pinning all of the above, and the full suite.
- **Outcomes declared before any live run:** none.
