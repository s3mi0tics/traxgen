# s55-t59 — s55-t45's recommendation: a finer run clock for race mode.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `probe_finish_frames.watch` (used by deliver) records each frame's capture time and the play tap's time in frames.json. Third wave of parallel work after Colby's "use it all".
- **Scope:** scripts/probe_finish_frames.py, tests/test_probe_finish_frames.py.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* frames.json carries `tap_time` and `frame_times`; offline tests with a fake clock.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.
