# s55-t62 — Why the calibration square's fitted map is 2% off D100's (s55-t54).

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** A calibration course using GOAL_RAILs like the ring boards D100 was fitted on, so the main session can render it and see which reference is off.
- **Scope:** scripts/probe_board_screen.py, tests/test_probe_board_screen.py.
- **Budget:** 40 minutes, no renders by the agent.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* A `--goal-kind` option (GOAL_RAIL or GOAL_BASIN) and a stated hypothesis for the 2%, with what each render outcome would mean.
  3. *Miss cases:* a claim without evidence; a file outside scope touched; for live runs, a burst-only finish counted.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.
