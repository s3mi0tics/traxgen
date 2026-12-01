# s55-t18 — the validator flags a rail past its drop limit

**Status:** DONE

**In one paragraph:** the validator has a 14th rule, RAIL_DROP_LIMIT. A STRAIGHT rail two or more past its limit (5, 7 or 8 small stackers for lengths 2, 3 or 4) is an ERROR, because the app does not draw it (s55-t11 measured limit+2). Exactly one past the limit is a WARNING. Nobody has played that case, and 6 rails in 6 app-saved corpus courses sit there, which hints the app allows limit+1. Over the 640 corpus courses, 3 courses raise ERRORs, all short rails at 21-22 (the read-only rail research's outliers). The format alone can't explain them; open question #39.

## Open (written before the work)

- **Goal:** a new rule, RAIL_DROP_LIMIT. A STRAIGHT rail whose two ends' heights differ by more than its length's limit (5, 7, 8 small stackers for lengths 2, 3, 4) is an ERROR, because the app does not draw it (s55-t11). Heights are tile heights plus the port's height on its face, `(y - 0.27) / 0.36` small stackers. Ends on pillars or balconies, and ends on a cell with no tile, are skipped (heights unknown).
- **Scope:** `traxgen/validator.py`, `tests/test_validator.py`.
- **Budget:** 30 minutes, with no renders.
- **Done check:**
  1. *Step:* the rule, registered.
  2. *True after:*
     - s55-t11's two over-limit tests are ERRORs, and its 14 within-limit tests are not;
     - the rule's firings across the corpus are counted and each one is explained;
     - the full suite is green.
  3. *Miss cases:*
     - The corpus has app-saved courses past the limit that the app plays, which would make the rule wrong. Count them before choosing ERROR over WARNING.
  4. *Reads:* the corpus at `~/Claude/Projects/traxgen-corpus/raw`.
  5. *Check:* the firing count over the corpus, then tests.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What changed:** `traxgen/validator.py` (`Rule.RAIL_DROP_LIMIT`, `_check_rail_drop_limit`, registered), `tests/test_validator.py` (12 tests).
- **Evidence:**
  - `task_check`: in scope. The new tests: 12 passed.
  - Corpus (640 parsed): 8 courses fire.
    - WARNING at limit+1: 2JCPSXVBWQ (2 cells, 0 to 6), 6RLIRZ87RW (10 to 4), JLC8D7D7SJ (18 to 12), KLISZQMOG4 (3 cells, 28 to 20), O9XUC98I8I (4 cells, 28 to 19), Q39WQRO8WX (21 to 12).
    - ERROR: 9AEECDMMIK (CURVE 129 to CANNON 108), EC5F4HNDRB (CROSS 8 to CURVE 30, CURVE 7 to 29), KLISZQMOG4 (CROSS 65 to 87).
  - Full suite: 1511 passed, **1 failed**: `tests/test_rail_board.py::test_each_board_round_trips_and_passes_validate[3]`. The negatives board holds over-limit rails on purpose, and the new rule flags them as designed. That test is out of this task's scope; fixed in s55-t19.
- **Decisions made inside the task:**
  - ERROR only from limit+2, the measured not-drawn case; WARNING at limit+1.
  - Ends not on a layer, or on a cell with more than one tile, are skipped.
- **For the record:**
  - `plan.md`, new #39: why do 3 app-saved courses hold short STRAIGHT rails with a 21-22 small-stacker height difference? Candidates: a height semantic this repo gets wrong for some stacks, or rails the app saved but does not draw. *Cheap test:* load 9AEECDMMIK by link and look at that rail.
  - New #40: does the app draw a rail one past its limit? *Cheap test:* a rail board of (2,6), (3,8), (4,9). Until then, `track_graph.RAIL_MAX_DROP` calls limit+1 "not drawn", which is unmeasured.
- **Friction:** the second out-of-scope regression tonight caused by a new check (after s55-t8). A rule's blast radius includes every test that validates a deliberately broken fixture.
- **Next:** s55-t19, `test_rail_board` expects RAIL_DROP_LIMIT on the negatives board and nowhere else; then the #40 board.
