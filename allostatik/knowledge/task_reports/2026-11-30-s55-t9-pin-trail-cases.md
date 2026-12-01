# s55-t9 — pin `probe_trail_cases` to the kinds it was built with

**Status:** DONE

**In one paragraph:** `probe_trail_cases` now searches with `SEARCH_SET`, Colby's set narrowed to STARTER, CURVE, CROSS and GOAL_RAIL, the kinds the s54 search held. All 11 cases rebuild with the same sha256 and keep their codes. The manifest matches the pre-change copy exactly. The three s55-t8 failures pass.

## Open (written before the work)

- **Goal:** s55-t8 taught the route search switches and the goal basin, which changed `probe_trail_cases`' two-pad cases. Their bytes no longer match the codes uploaded in s54-t6 and s55-t2. Pin the script's searches to the kinds the s54 search held (STARTER, CURVE, CROSS, GOAL_RAIL), so every case rebuilds byte-identically.
- **Scope:** `scripts/probe_trail_cases.py`, `tests/test_probe_trail_cases.py`.
- **Budget:** 15 minutes, with no renders.
- **Done check:**
  1. *Step:* search with an inventory holding only the s54 kinds; validation still runs against the case's own set.
  2. *True after:* every case's sha256 equals `screenshots/trail_cases/cases.json`'s, and the suite is green.
  3. *Miss cases:* the manifest is rewritten to the new bytes; validation moves to the pinned inventory.
  4. *Reads:* the existing `cases.json`, before any rebuild.
  5. *Check:* a build-only run reuses all 11 codes (the reuse is keyed on sha256), and a test pins the kinds.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What changed:** `scripts/probe_trail_cases.py` (`CASE_KINDS`, `SEARCH_SET`, used by `short_routes` and `long_course`) and `tests/test_probe_trail_cases.py` (one test pinning the kinds).
- **Evidence:**
  - `task_check`: in scope. `tests/test_probe_trail_cases.py`: all pass.
  - The build-only run reused all 11 codes.
  - `diff` of name, sha256 and code between the manifest saved before the change and the rebuilt one: identical.
- **Decisions made inside the task:** validation still runs against each case's own set (Colby's set, or TWO_PAD_SET); only the search is narrowed.
- **For the record:** nothing beyond s55-t8's note.
- **Friction:** an insert landed between `@cache` and its function. ruff caught it as a syntax error, but the same command still printed `IDENTICAL`, comparing a manifest that never got rewritten. A comparison after a failed build compares nothing. I reran it after the fix.
- **Next:** the rail experiment (from the s55 read-only rail research): four courses with a raised STARTER, STRAIGHT rails and a GOAL_BASIN or a CURVE then GOAL_RAIL.
