# s57-t15 — height_pieces reads placement under either key; a stale comment in probe_corpus_rails

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `height_pieces.py`'s judge line reads the play-button reading through `android.placement_of` (s57-t12's follow-up), and `probe_corpus_rails.py`'s REPRO_LEVEL comment names `route_search.LEVEL_SMALL` rather than DROP_GAP (s57-t8's s55-t61 row).
- **Scope:** scripts/height_pieces.py,scripts/probe_corpus_rails.py
- **Budget:** 20 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* no `meta.get('validity')` left in `height_pieces.py`; the comment names the right constant and value (6 = LEVEL_SMALL; tiles stand at LEVEL_DROP_GAP = 7, D128); the two scripts' test files pass.
  3. *Miss cases:* the reading still says None for frames written after s57-t12; the comment names a value the code does not hold.
  4. *Reads:* the two lines, `route_search.LEVEL_SMALL` and `LEVEL_DROP_GAP` printed live (6, 7).
  5. *Check:* `grep -n validity scripts/height_pieces.py` empty, and `pytest tests/test_height_pieces.py tests/test_probe_corpus_rails.py` passing.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
