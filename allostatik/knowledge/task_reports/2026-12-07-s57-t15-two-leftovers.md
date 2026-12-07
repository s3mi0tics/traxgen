# s57-t15 — height_pieces reads placement under either key; a stale comment in probe_corpus_rails

**Status:** DONE

**In one paragraph:** Two one-line leftovers fixed. `height_pieces.py` now reads the play-button reading under either key, so frames saved after s57-t12 no longer print `placement None`. The repro comment in `probe_corpus_rails.py` names the constant that actually holds 6.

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

- **What happened:** two `sed` edits, lint, the two scripts' test files, `task_check`.
- **What changed:** `scripts/height_pieces.py` (imports `placement_of`; both judge lines use it), `scripts/probe_corpus_rails.py` (REPRO_LEVEL's comment).
- **Evidence:** `51 passed in 2.56s`; ruff all checks passed; `s57-t15: in scope -- 2 files changed since open commit 0a19884, all declared`. `route_search.LEVEL_SMALL` 6, `LEVEL_DROP_GAP` 7, `heights.LEVEL_RAISE` 1, printed live.
- **Decisions made inside the task:** none.
- **For the record:** s57-t8's s55-t61 PARTLY row is now fully done (with s57-t10's `height_pieces` names).
- **Friction:** none.
- **Next:** none.
