# s55-t67 — merge s55-t61 (+1 on levels) with the out-of-scope test updates it needs

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** s55-t61 applied the +1 level height. It left 15 failing tests in files outside its scope, each pinning the old reading: 13 in `tests/test_height_pieces.py` and 2 in `tests/test_probe_corpus_rails.py`. Merge s55-t61's branch here, update those tests to the measured reading, and point `scripts/perpetual_probe.py` at `CATCH_STEP_GAP`. The scope declares t61's files because they arrive in this task's merge.
- **Scope:** as the TASK-OPEN line.
- **Budget:** 20 minutes.
- **Done check:**
  1. *Step:* the merge and the three updates.
  2. *True after:* the full suite is green.
  3. *Miss cases:* a test loosened rather than updated to the measured value.
  4. *Reads:* the suite.
  5. *Check:* the full suite.
- **Outcomes declared before any live run:** none.
