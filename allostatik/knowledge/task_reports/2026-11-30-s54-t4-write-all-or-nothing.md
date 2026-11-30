# s54-t4 — a run writes all its courses or none, and the default search is pinned

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** fix what s54-t3's interrogate proved. Every output path is checked before the first write: an existing directory, or a missing parent, refuses the run with exit 2 and writes nothing. And the bytes of the default `--search` course are pinned, which pins `DEFAULT_MAX_PIECES` and `order_key`'s tie-break.
- **Scope:** `traxgen/__main__.py`, `traxgen/route_search.py` (the "cheap to list, dear to check" docstring), `tests/test_main.py`.
- **Budget:** 30 minutes.
- **Done check:**
  1. *Step:* a pre-write check of every target, then the tests.
  2. *True after:*
     - `--count 3` with the 2nd target an existing directory exits 2, writes no file, and prints no traceback.
     - A missing parent directory does the same, for N=1 and for N>1.
     - The default `--search` course hashes to `48d867ff4505...`.
     - The default bytes without `--search` are unchanged.
  3. *Miss cases:*
     - The check runs after the first write.
     - The check covers only N>1.
     - The pinned-bytes test passes under a mutated `DEFAULT_MAX_PIECES` or a swapped pad tie-break.
  4. *Reads:*
     - `uv run pytest`.
     - The two t3 repros, rerun against the CLI.
     - Mutants of `DEFAULT_MAX_PIECES` (3 to 2) and of `order_key` (pad x before y), each run against `tests/test_main.py`.
  5. *Check:* the suite passes, both repros exit 2 with an empty output directory, and both mutants fail at least one test.
- **Outcomes declared before any live run:** none, because there is no live run.

t3's close was committed (`743e791`) before its `task_check` passed. The chained command ran the commit after the check failed. The check failed only on the interrogate agents' untracked scratch worktrees, and those were removed. A rerun then read `s54-t3: in scope -- 2 files changed since open commit 48b7c9b, all declared`.
