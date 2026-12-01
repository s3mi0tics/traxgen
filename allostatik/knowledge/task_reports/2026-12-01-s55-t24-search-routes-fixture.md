# s55-t24 — `test_search_routes` searches what the script searches

**Status:** DONE

**In one paragraph:** `test_search_routes`' fixture now searches `search_routes.SEARCH_SET`, the script's own set, and the file runs in 8.8 s instead of about 300 s. The full suite: 1524 passed in 313 s, against 997 s at s55-t22's close.

## Open (written before the work)

- **Goal:** the `routes` fixture searches `PRO_VERTICAL_STARTER_SET`, which since s55-t8 includes switches, the goal basin and THREEWAY. The script searches `SEARCH_SET` (the s52 kinds, s55-t13). The fixture uses `search_routes.SEARCH_SET`, so the tests test the script, and quickly.
- **Scope:** `tests/test_search_routes.py`.
- **Budget:** 10 minutes.
- **Done check:**
  1. *Step:* one line.
  2. *True after:* the file's tests pass in seconds, and the full suite is green.
  3. *Miss cases:* the picks change.
  4. *Reads:* the test file.
  5. *Check:* `--durations` on the file, then the suite.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What changed:** `tests/test_search_routes.py` (the fixture's inventory).
- **Evidence:** `task_check`: in scope. File: 3 passed in 8.78 s. Full suite: 1524 passed, 312.68 s.
- **Decisions made inside the task:** none.
- **For the record:** see s55-t23's observation.
- **Friction:** none.
- **Next:** the next item of plan or vision work.
