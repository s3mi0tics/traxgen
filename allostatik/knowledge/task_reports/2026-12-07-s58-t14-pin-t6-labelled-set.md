# s58-t14 — pin s58-t6's tests to the s57 labelled set

**Status:** OPEN

**In one paragraph:** (written at close)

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

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
