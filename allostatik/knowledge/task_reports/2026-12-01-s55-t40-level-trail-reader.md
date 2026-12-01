# s55-t40 — A trail rule that reads a finish on a course with a transparent level (the alternative to #42).

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Offline on every saved level run (s55-t26, t28, t32, t37), labelled by burst plus the bounce frames: teach `trail` to judge drop, spiral and funnel courses, and let deliver hand out level courses judged so. Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** traxgen/trail.py, tests/test_trail.py, scripts/deliver.py, tests/test_deliver.py.
- **Budget:** 90 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* A rule that reads every saved level run the way the burst and frames do, with 0 false finishes, and the existing dataset unchanged (17/0/10/2).
  3. *Miss cases:* A rule fitted to the labels; the PROBOOK12 dataset regressing; deliver handing out an unread course.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none by the agent; the main session declares before its live check.
