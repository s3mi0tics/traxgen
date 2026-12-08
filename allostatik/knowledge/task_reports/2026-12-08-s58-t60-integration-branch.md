# s58-t60 — one branch holding every change that waits for Colby

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Build `s58-approvals`, a branch that merges every branch waiting for Colby (`s58-t16`, `s58-t20`, `s58-t42`, `s58-t42-followups`, `s58-t45`, `s58-t48`) on top of main, with their conflicts resolved and the full suite green, so a yes to all is one merge; and record, for each branch alone, whether it merges cleanly onto main.
- **Scope:** the files those branches change (listed on the TASK-OPEN line), plus `tests/test_probe_hidden_miss.py` (s58-t45 flips two pins there).
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* merge the six branches one at a time onto this task's branch in the order the s58-t55 page lists them, resolving each conflict and fixing what the combination breaks (s58-t55 names two: stale `traxgen.plates` imports in t16, and t16 against t42-followups in `tests/test_audit_checker_corpus.py`).
  2. *True after:* the full suite passes on the combined branch; a table says, for each branch alone onto main, clean or the conflicting files.
  3. *Miss cases:* a conflict resolved by dropping one side's change; a test skipped to make the suite pass; main changed.
  4. *Reads:* the six branches, the full suite, `git merge-tree` or a scratch merge per branch.
  5. *Check:* the full suite's summary line on the combined branch, and the per-branch table.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
