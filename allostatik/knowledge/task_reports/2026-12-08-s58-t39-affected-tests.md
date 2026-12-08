# s58-t39 — affected_tests: the tests that touch what a change changed

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** A script that lists every test file importing, directly or through other modules, the files a branch changed, so an agent that may not run the whole suite still runs every test its change can break (s58-t37: two breaks got through because agents ran only their own tests).
- **Scope:** `scripts/affected_tests.py`, `tests/test_affected_tests.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* from `git diff --name-only BASE`, follow imports backwards through `traxgen/`, `scripts/` and `tests/` (stdlib `ast`), and print the test files to run, or `pytest` arguments with `--run`.
  2. *True after:* for s58-t26's change (`scripts/piece_timing.py`), it lists `tests/test_probe_race.py` and `tests/test_race_result.py` beside `tests/test_piece_timing.py`.
  3. *Miss cases:* an import inside a function missed; `from scripts import x` read as importing `scripts` only; a changed test file not listed itself.
  4. *Reads:* the repo's Python files.
  5. *Check:* the test pins the s58-t26 case on the real repo and covers a function-level import, and the script runs in under 10 seconds.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
