# s59-t52 — close the two-marble state search's four branches as archive tags (Colby's yes)

**Status:** open

## Open (written before the work)

- **Goal:** Close `s59-t17`, `s58-t48`, `s58-t60` and `s58-t66` as tags `archive/<branch>`, after bringing onto main each branch's own closed report where main's copy is older and main never edited it since the fork.
- **Scope:** `allostatik/knowledge/task_reports/`
- **Budget:** 15 minutes; git only.
- **Done check:**
  1. *Step:* copy `s58-t48`'s and `s58-t60`'s reports from their branches (main's copies say OPEN and were not edited on main since each fork); keep main's `s58-t66` report (main's says STOPPED and is newer); `s59-t17`'s is already identical; tag each branch, check the tag equals the branch, delete it.
  2. *True after:* each branch is reachable as `archive/<branch>`; main holds each task's closed report; no branch is deleted without its tag.
  3. *Miss cases:* a report overwritten where main had the newer text; a branch deleted before its tag exists; a worktree left pointing at a deleted branch.
  4. *Reads:* each report's status line on main and on its branch; `git merge-base` diffs; `git tag`, `git branch`.
  5. *Check:* `git branch` lists none of the four; `git rev-parse archive/<b>` gives each branch's last commit.
