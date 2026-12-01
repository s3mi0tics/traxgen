# s55-t38 — #43: the checker refuses what the app draws as an empty board

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s55-t37's first live run loaded empty boards for two reasons: a drop piece on the level cell above a pillar, and a rail whose level end named the baseplate. The checker said VALID to both. Now:
  - a tile on a level cell that holds a pillar's top reads UNMEASURED;
  - a rail end whose retainer holds no tile at that cell is a rail to nothing, so it reads INVALID ("dead end") or, for a launch pad, "no marble loads".
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 25 minutes.
- **Done check:**
  1. *Step:* the two checks.
  2. *True after:* s55-t37's first-run course c1 (`screenshots/deliver/20261201-035316/c1.course`) no longer reads VALID; every earlier live record still reads as before; the full suite is green.
  3. *Miss cases:* a rail end on a cell whose tile sits on another layer reads VALID.
  4. *Reads:* the saved course file.
  5. *Check:* a test built from that course's structure (rebuilt with the bug, not the file, so the test runs anywhere), plus the suite.
- **Outcomes declared before any live run:** none, because there is no live run.
