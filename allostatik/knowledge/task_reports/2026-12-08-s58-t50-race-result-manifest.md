# s58-t50 — race_result reads any race manifest

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** `race_result` reads only `screenshots/race/race.json`, so it cannot read s58-t44's race-search boards; give it `--manifest PATH` so tonight's live race run can be read.
- **Scope:** `scripts/race_result.py`, `tests/test_race_result.py`.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* add `--manifest`, defaulting to today's path, and read rows the way `board_lanes` already lays them out.
  2. *True after:* `race_result --manifest screenshots/race_search/race_search.json` prints each board, or says it has not been played and how to play it.
  3. *Miss cases:* the default path changed; a row field read under a different name in the new manifest; s58-t29's readings changed.
  4. *Reads:* `screenshots/race_search/race_search.json`, `screenshots/race/race.json`, the tests.
  5. *Check:* a test reads a race-search row through `--manifest`, and the existing tests still pass unchanged.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
