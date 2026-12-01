# s55-t42 — Plan item 10: the pre-existing ruff findings, outside the files other s55 tasks own.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Fix every ruff finding in the declared files without behaviour change. Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** the 22 files in the TASK-OPEN line.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* ruff clean on those files and the full suite green.
  3. *Miss cases:* A fix that changes behaviour; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none, no live run.
