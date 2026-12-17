# s59 overnight playbook (2026-12-17, 00:30 to about 07:30)

How the main session runs the night of 2026-12-16 to 17 while Colby sleeps. The method is AgentField's, mapped onto the task routine (`workflow.md`, Part 2): the main session plans, task agents in worktrees do the work, and the main session checks each one before it merges. Colby reviews the result in the morning, not each step.

## Roles

- **Planner and verifier: the main session.** It opens every task (`TASK-OPEN` and the open commit) before its agent starts. It merges a branch only after `task_check` passes and the affected tests pass on the merged result. It runs the emulator, one live job at a time, and writes the ledger.
- **Workers: one `pstack:poteto-agent` per task, each in its own git worktree,** on the branch `s59-tN` cut from that task's open commit. A worker commits on its branch and never touches main.
- **Reviewer:** a diff that touches the grader (`trail.py`'s verdicts, `deliver`'s hand-out rule and labels, `night.py`'s alarms) gets one fresh adversarial reviewer, scoped to the diff, before it merges.

## What a task can end as

- **DONE.** Verify, then merge.
- **RETRY once, changed.** A worker that fails for a reason its report names gets one more run with the reason in its brief.
- **SPLIT.** Work too large for one task: merge the finished part, and open the rest as a new task.
- **STOPPED with a question for Colby.** One of the task routine's four stop reasons fired. Tasks that don't depend on it go on.
- **FAILED twice.** The work is left on its branch and goes in the morning report.

## Caps

- Each worker gets 120 minutes and no renders. Tests run with `-n 2` at most, the affected tests first (`scripts.affected_tests`).
- While the emulator runs, no parallel test suites (`-n 0` only), and no new code workers.
- No pushes. Nothing still waiting on Colby's call gets merged.

## Order

1. **Code** (about 00:30 to 02:00), in parallel: the night's stop rules (calls 1 and 2); t68's two bugs; the goal-hidden bucket (calls 3 and 5); the checker merges (calls 6 and 7); the switch guard (call 8); a summary of each leftover branch; the record-conversion study; the night plan, with the call 6 and 7 boards.
2. **Live** (about 02:00 to 07:30): a control render on `s58-t63` (merge it if the render hashes `6a0e12a3...`), then the proof night. The night runs from its own checkout outside the repo, pinned to one commit, so merges during the night can't change the code it runs.
3. **Morning:** the report in `Claude outputs/`, with every item waiting on Colby. The session stays open; its close waits for Colby's push.

## Night stop rules

D132's rules, with Colby's s59 swap rule in place of the swap stop (`s59-colby-calls.md`, call 1). Finish line: none; the window ends at 07:30.

## Decision trail

`s59-overnight-decisions.tsv`, beside this file: one row per decision the main session makes alone, giving what, why, evidence and result.

## Change of plan, 01:25: no night tonight

The control render (s59-t9) failed twice before it reached the course: GraviTrax died at launch under memory pressure (#70). Then Claude Code itself stopped the render and the keep-awake command, because the Mac ran critically low on memory. Its note says not to restart either without Colby. A night is a background command too, so it would be stopped the same way. The proof night and `s58-t63`'s merge carry over to a Mac with memory freed (Docker Desktop's 10 GB VM quit, or a restart). The rest of the night is merges, light text work and the morning report. No more emulator work tonight.

## Where it stands, 04:15

Every task is closed (s59-t1 to t24; t9 and t17 STOPPED for Colby). The whole suite on main passes: 2,474 tests. The morning report is `Claude outputs/traxgen-s59-morning-report-2026-12-17.md`, and the close draft is `Claude outputs/s59-close-draft.md`. Nothing more runs tonight. The first heartbeat at or after 07:00 sends the morning report to Colby's phone with SendUserFile, once. Later heartbeats do nothing.
