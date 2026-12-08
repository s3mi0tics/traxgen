# s58-t14 — pin s58-t6's tests to the s57 labelled set

**Status:** DONE

**In one paragraph:** s58-t6's tests counted every labelled run on disk, so s58-t1's 16 new runs turned main red (142 became 158). `eval_hidden_miss` now defaults to the runs saved before s58's first deliver folder, and its tests pass again with tonight's runs on disk.

## Open (written before the work)

- **Goal:** s58-t6's two tests count the labelled runs on disk, and s58-t1's live round added 16 more, so main is red; pin them to the 142 runs s57-t21 scored.
- **Scope:** `scripts/eval_hidden_miss.py`, `tests/test_eval_hidden_miss.py`.
- **Budget:** 15 minutes, no renders.
- **Done check:**
  1. *Step:* give `eval_hidden_miss` a cutoff so its default set is the runs saved before s58 (deliver folders stamped before `20261207-2243`), and have the tests use it.
  2. *True after:* the tests pass on main with s58's runs on disk, and keep passing as the night adds more.
  3. *Miss cases:* the count assertion loosened instead of the set pinned; a cutoff that also drops pre-s58 runs.
  4. *Reads:* the labelled runs on disk, the full suite.
  5. *Check:* the full suite passes, and the pinned set is 142 runs, 15 missed, as before.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** the full suite on main failed 2 tests, both in `tests/test_eval_hidden_miss.py`, on `assert 158 == 142`. Added `S58_FIRST_DELIVER` and `s57_runs()`; `cases()` uses it by default.
- **What changed:** `scripts/eval_hidden_miss.py` only; the tests needed no change.
- **Evidence:** `s58-t14: in scope -- 1 files changed since open commit b30df5c, all declared`; `tests/test_eval_hidden_miss.py` 22 passed; ruff clean.
- **Decisions made inside the task:** pin the set by the deliver folder stamp, not by loosening the counts, so the 142-run numbers in the s58-t6 proposal stay reproducible.
- **For the record:** a test that counts gitignored data on disk breaks the first time a live run adds to it; pin such sets by date or list (candidate observation).
- **Friction:** none.
- **Next:** none.
