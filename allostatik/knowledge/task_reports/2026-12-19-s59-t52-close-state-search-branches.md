# s59-t52 — close the two-marble state search's four branches as archive tags (Colby's yes)

**Status:** DONE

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

## Close

- **What happened:** Colby said yes ("sure") to closing the two-marble state search. The step-down rule (s59-t45, merged today) decides all 15 sampled courses it was held for (s59-t38: each was a raised pad beside a lower switch, measured on the sample). Two of the four reports existed on main only as OPEN copies. Main had not edited them since each branch forked, so the branch's closed text came over. Main's `s58-t66` report is newer (STOPPED) and stays. `s59-t17`'s report was already identical.
- **What changed:** `2026-12-08-s58-t48-switch-state-prototype.md`, `2026-12-08-s58-t60-integration-branch.md` (from their branches). Tags `archive/s59-t17` (0e38a7d), `archive/s58-t48` (d69553e), `archive/s58-t60` (ab12d1d), `archive/s58-t66` (b0db7c3). The four branches were deleted, each only after its tag compared equal.
- **Evidence:** `git branch` lists none of the four.
- **Decisions:** keep main's `s58-t66` report, because main's copy changed after the fork and the branch's says OPEN.
- **For the record:** plan.md's #27 (the state search held "until a generated course sends two marbles through one switch") is closed by Colby's call. The work is at `archive/s59-t17`. Its revival trigger stays the same: a generated course the step rule leaves UNMEASURED for a second marble at a switch.
- **Next:** none.
