# s59-t6 — what each leftover branch holds, for Colby's merge-or-close call

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** For every unmerged branch not covered by Colby's ten calls (`s58-t56`, `s58-t58`, `s58-t60`, `s58-t63`, `s58-t65`, `s58-t66`, and the seven `s54-*` branches), say in plain words what it holds, whether its work is already on main (by patch id or file content), whether it merges clean, and a pick: merge, close, or keep.
- **Scope:** `allostatik/knowledge/task_reports/`
- **Budget:** 90 minutes, read-only on main; scratch merges only in this worktree, never committed to main.
- **Done check:**
  1. *Step:* read each branch's diff and report; check `git cherry` and file content against main; try each merge in this worktree and abort it.
  2. *True after:* the report has one plain paragraph per branch with its pick and price.
  3. *Miss cases:* a branch judged from its name; a merge left in progress; `s54-rule-*`'s `scripts/eval_goal_rail_*.py` called on main without checking.
  4. *Reads:* `git log`, `git cherry`, each branch's task report.
  5. *Check:* the report names all thirteen branches and quotes the merge result for each.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
