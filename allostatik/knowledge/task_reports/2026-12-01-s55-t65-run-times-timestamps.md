# s55-t65 — s55-t45's run-time analysis uses t59's `tap_time` and `frame_times` when frames.json has them.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Prefer recorded timestamps over file mtimes; report which runs have them.
- **Scope:** scripts/analyze_run_times.py, tests/test_analyze_run_times.py.
- **Budget:** 30 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* Runs with timestamps are timed from the tap; others fall back as before; tests with a fake record.
  3. *Miss cases:* a claim without evidence; a file outside scope touched; for live runs, a burst-only finish counted.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.
