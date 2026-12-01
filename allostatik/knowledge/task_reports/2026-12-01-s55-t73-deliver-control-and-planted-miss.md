# s55-t73 — The grader integrity gap s55-t44 named: deliver renders no control and plants no miss.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Each deliver boot first plays the control `KN6F459ZR3` (D115 hash) and one planted miss (a turned goal rail), and the run fails loudly if either reads wrong. Fifth wave, hard deadline 07:25.
- **Scope:** scripts/deliver.py, tests/test_deliver.py.
- **Budget:** 30 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* as the goal, with the full suite green.
  3. *Miss cases:* a claim without evidence; anything fitted to the cases it explains.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree, and the suite after merge.
- **Outcomes declared before any live run:** none.
