# s54-t4 — a run writes all its courses or none, and the default search is pinned

**Status:** DONE

**In one paragraph:** `generate` now checks every output path before it writes any course. If any target is an existing directory, or its parent folder is missing, the run exits 2 with one line and writes nothing; before, some files were left behind and the run died with a traceback. The first course `--search` hands out with no other flags is pinned by its bytes, so a change to the default piece cap or to the order's tie-break now fails a test. Both were proven by mutants. The N=1 traceback cases that predate s54 are fixed by the same check.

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

## Close

- **What happened:** added `_unwritable(paths)`, called after validation and before the first write, and documented exit 2's new case. Reworded `generate_routes`' docstring, since interrogate measured listing at about 91% of the cost. Added five tests to `tests/test_main.py`.
- **What changed:** `traxgen/__main__.py`, `traxgen/route_search.py`, `tests/test_main.py`.
- **Evidence:**
  - `s54-t4: in scope -- 3 files changed since open commit 283e329, all declared`.
  - Full suite: 1342 passed, 1 deselected. After a docstring line wrap, `tests/test_main.py` passes 30/30 and ruff is clean.
  - The t3 repros on the real CLI:
    - `p-2.course` as a directory: `exit=2`, and only `p-2.course` is in the folder.
    - A missing parent: `exit=2`, with no traceback.
  - Default bytes are still `1ede9be9e5a843b1`.
  - Mutants run against `tests/test_main.py`:
    - `DEFAULT_MAX_PIECES = 2`: 1 failed, 29 passed.
    - `order_key` with pad x before y: 1 failed, 29 passed.
- **Decisions made inside the task:**
  - An unwritable target is exit 2, as a usage error, rather than a new exit code.
  - The check runs after validation, so a course that fails validation still reports exit 1 first.
  - True atomicity across N files (temp files plus rename) was not built. Checking the targets covers every failure interrogate proved, and the rest (a full disk, a race) is outside what a CLI like this guards.
- **For the record:** nothing beyond t1's items, plus "a `generate` run writes all its courses or none" in the `--search` decision row.
- **Friction:** see the note under *Open* about t3's close.
- **Next:** s54-t5, the live render of a searched course, judged by its trail.
