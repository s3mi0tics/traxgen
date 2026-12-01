# s55-t61 — A piece on a transparent level stands at round(layer_height/0.36) + 1 (s55-t39 corpus, s55-t52 live): apply it coherently.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `heights.py` adds 1 for tiles on a LARGE_LAYER/SMALL_LAYER; `track_graph`'s DROP_GAP and the level-rail rule follow (the "must fall" rule folds into the ordinary rising rule); `route_search` builds levels so its routes keep their played geometry; the validator's RAIL_DROP_LIMIT reads the six one-past corpus rails as within the limit.
- **Scope:** traxgen/heights.py, tests/test_heights.py, traxgen/track_graph.py, tests/test_track_graph.py, traxgen/route_search.py, tests/test_route_search.py, traxgen/validator.py, tests/test_validator.py.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* Every s55 live level record (height_pieces, deliver level runs, rail_board, probe_rails, corpus_rails repro) reads as the app played it; the six one-past corpus rails clear; generated level courses keep the bytes they were played with, or the change is named.
  3. *Miss cases:* a claim without evidence; a file outside scope touched; for live runs, a burst-only finish counted.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.
