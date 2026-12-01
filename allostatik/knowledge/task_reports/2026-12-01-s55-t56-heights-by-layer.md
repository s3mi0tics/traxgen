# s55-t56 — One home for tile heights: `heights.py` gives each tile's height keyed by layer, and the validator stops copying its arithmetic (s55-t43's note).

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** A layer-keyed heights function in `heights.py`; `validator._node_heights` uses it. Third wave of parallel work after Colby's "use it all".
- **Scope:** traxgen/heights.py, tests/test_heights.py, traxgen/validator.py, tests/test_validator.py.
- **Budget:** 40 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* No behaviour change: every validator test and every corpus count from s55-t43 unchanged.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.
