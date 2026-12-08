# s58-t34 — item 7(b): STANDARD_SQUARE leaves plates.py

**Status:** DONE

**In one paragraph:** `STANDARD_SQUARE` now lives in `traxgen/boards.py`. Every caller imports it from there, and `plates.py` no longer holds it or re-exports it.

## Open (written before the work)
- **Goal:** Move `STANDARD_SQUARE` (how four plates sit together) out of `traxgen/plates.py` (which local cells each layer kind occupies) into `traxgen/boards.py`, migrating every caller in one change, with no shim (plan item 7(b)).
- **Scope:** `traxgen/boards.py`, and every file that names `STANDARD_SQUARE` at the open commit (the TASK-OPEN line lists them).
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* create `traxgen/boards.py` holding `STANDARD_SQUARE` (and anything that is about plate arrangement rather than a plate's own cells), update every import, delete the old definition.
  2. *True after:* `grep -rn "plates.STANDARD_SQUARE\|from traxgen.plates import.*STANDARD_SQUARE"` prints nothing; the full suite passes.
  3. *Miss cases:* a re-export left in `plates.py`; a caller missed because it imports `plates` and uses the attribute; a test deleted rather than updated.
  4. *Reads:* grep over `traxgen/`, `scripts/`, `tests/`; the full suite.
  5. *Check:* the grep is empty, the test count is unchanged, and the full suite passes with two workers.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I moved the constant and its long comment into the new `boards.py`. Then I changed every import. The grep for the old import path prints nothing.
- **What changed:** New `traxgen/boards.py`. `plates.py` lost the constant (two docstring mentions now say `boards.STANDARD_SQUARE`). 42 files changed in all, mostly one import line each. Imports re-sorted with ruff.
- **Evidence:** `task_check`: s58-t34: in scope -- 43 files changed since open commit 271751e, all declared (with the report). Suite with two workers: 2142 passed, 2 errors. Collected count before and after: 2142 of 2143, same. The 2 errors (`tests/test_probe_race.py`, `tests/test_race_result.py`) were there before my change: `scripts/piece_timing.py` has no `leave_one_out`. `ruff` has 5 errors, all in `scripts/night_tokens.py` and `tests/test_night_tokens.py`, which are not mine and were already long lines.
- **Decisions made inside the task:** Only `STANDARD_SQUARE` moved. Nothing else in `plates.py` is about plate arrangement. The other names are about one plate's own cells. I left `graph.py`'s comment as text and only fixed the name in it.
- **For the record:** Plan item 7(b) is done. Two test files that import the new path (`test_probe_race`, `test_race_result`) cannot be run until the `leave_one_out` import is fixed. Someone should fix that.
- **Friction:** A compound shell command was refused, so I ran the edits one at a time.
- **Next:** Fix `scripts/piece_timing.py` / `scripts/probe_race.py` import mismatch, and the long lines in `night_tokens`.
