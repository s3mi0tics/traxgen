# s57-t10 — stale pointers and names that s57-t8 found in code and docs

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Fix the code- and doc-side items s57-t8 listed as dropped: `read_ring_board`'s default frame folder for `5H5NQ7HT7D` (s55-t49), the stale line in `docs/refs/layer-kinds-and-world-coords.md` (s52-t7), `probe_plate_arrangement.py`'s "item 5" for v7 (s52-t7), and `height_pieces.py`'s `LEVEL_SMALL` and `*_rail` / `*_fall1` / `*_fall2` names (s55-t61).
- **Scope:** scripts/read_ring_board.py,tests/test_read_ring_board.py,docs/refs/layer-kinds-and-world-coords.md,scripts/probe_plate_arrangement.py,scripts/height_pieces.py,tests/test_height_pieces.py
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* each of the four items is fixed or, where a rename would break a manifest already on disk, the report says so and leaves a comment instead; tests pass.
  3. *Miss cases:* a rename that breaks reading a manifest on disk (`screenshots/height_pieces/cases.json` keys); `read_ring_board` changed so it still silently reads a tutorial frame for some other code; a doc line rewritten with a figure not re-derived.
  4. *Reads:* s57-t8's report rows 10 and 13 and its s55-t61 PARTLY row; the four files; `screenshots/height_pieces/cases.json`.
  5. *Check:* the full suite's summary line with zero failures beyond the three s57-t9 owns, and the report's per-item line.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
