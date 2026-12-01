# s55-t44 — Plan item 20: a proposal for Colby’s five decisions on the unattended loop.

**Status:** DONE

**In one paragraph:** `allostatik/knowledge/docs/unattended-loop-proposal.md` lays out plan item 20's five decisions for Colby, each with two or three options, their costs and a recommended pick, grounded in what s55's overnight run showed. The picks: (1) Claude Code on the Mac, as s55 ran; (2) direct upload with a nightly cap of about 150; (3) gate the grader, locked decisions, pushes and his hands, but not other harness code; (4) a finish line of piece coverage plus K random palettes, which corpus copies and near-copies can't meet; (5) a time window plus caps and fail-stops (two dead boots in a row, swap over 5 GB, control or planted-miss alarm). It also defines a round (one `deliver` run inside one task), the grader (trail verdict plus a declared outcome on `deliver`'s own verdict), and a failure-mode table. The one real gap between s55 and an unattended loop: `deliver` runs no control render and no planted miss per round. Nothing is decided.

## Open (written before the work)

- **Goal:** A written proposal, one recommendation per decision, grounded in what s55 learned running unattended. Run in parallel with s55-t39 to t45 after Colby's "use it all" (05:30), each task in its own worktree with a disjoint scope; only the main session writes the ledger and the shared record.
- **Scope:** allostatik/knowledge/docs/unattended-loop-proposal.md.
- **Budget:** 45 minutes.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* The five decisions each with options, a pick and its cost, citing the s55 reports.
  3. *Miss cases:* Deciding for Colby.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the task's worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none, no live run.

## Close

- **What happened:** read the s55 log entry, task reports t2, t7, t8, t15, t17, t26, t31, t33, t35, t36, t37, `scripts/deliver.py`, the task routine, observations #21, #70, #80, #81, #83-#88, and environment.md. Counted the nine `deliver` manifests on disk (52 rows: 46 finished by trail, 1 unread, 1 no run, 4 burst-only level courses withheld) and their wall-clock spans (4 to 7 minutes). Wrote the proposal.
- **What changed:** `allostatik/knowledge/docs/unattended-loop-proposal.md` (new) and this report.
- **Evidence:** `task_check`: `s55-t44: in scope -- 2 files changed since open commit 249efc9, all declared`. No code or tests touched, no live run.
- **Decisions made inside the task:** none for the project. Inside the proposal, the recommended numbers (150 uploads, 5 GB swap, K = 10, two dead boots) are proposals labelled as such.
- **For the record:**
  - `plan.md` item 20: the five decisions now have a written proposal, `knowledge/docs/unattended-loop-proposal.md`; still Colby's.
  - `plan.md` item 20: `deliver` runs no control render (D115) and no planted miss (#81) per boot or round; that is the gap before an unattended loop.
  - s55's total token use was not measured, so a token budget has nothing to stand on yet.
- **Friction:** this report's file existed at open with Status OPEN but was not in the TASK-OPEN scope line; the brief said it is always in scope, as the routine says.
- **Next:** Colby reads the proposal and takes the decisions one at a time, #42 first.
