# s58-t66 — the approvals branch and the decisions page, brought up to date

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Three more branches now wait for Colby (`s58-t56` switch loop, `s58-t58` validator rail length, `s58-t63` polling fix). Merge them onto s58-t60's approvals branch with their companion fixes (s58-t58's test in `tests/test_probe_rail_limit.py` and the duplicate rule in `scripts/probe_rail_limit.py`; s58-t56's assert in `tests/test_switch_state.py`), keep the full suite green, and add them to `allostatik/knowledge/docs/s58-decisions-for-colby.md` with tonight's later findings (the grader alarm and its corrected cause, block B, the tower proposal).
- **Scope:** the files on the TASK-OPEN line.
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* in this task's worktree, merge `s58-t60`, then `s58-t56`, `s58-t58`, `s58-t63`, fixing what each combination breaks without dropping either side; update the decisions page.
  2. *True after:* the full suite passes on the combined branch; each of the three new branches also merges alone onto main cleanly or the page says what conflicts; the page lists every branch not on main with a pick and its price.
  3. *Miss cases:* a test skipped to pass; a companion fix missing, so a branch merged alone would fail; the page's numbers not traceable to a report.
  4. *Reads:* the branches, their reports (s58-t56, t58, t63, t33, t61), the full suite.
  5. *Check:* the full suite's summary on the combined branch, the per-branch table, and every branch in `git branch --list 's58-*'` not merged into main appearing on the page.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
