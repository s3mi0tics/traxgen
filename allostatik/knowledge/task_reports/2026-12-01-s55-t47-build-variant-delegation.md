# s55-t47 — Plan item 7(a): `build_variant` delegates to `build_course`.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Replace the sweep script's own course builder with `layout.build_course`, making its byte-identity guards real (s24 panel). Second wave of parallel tasks after Colby's "use it all"; own worktree, disjoint scope.
- **Scope:** scripts/sweep_starter_rotation.py, tests/test_sweep_starter_rotation.py.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* The bytes of every variant are unchanged; the guard catches a generator-drift mutation it missed before.
  3. *Miss cases:* a claim without its evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none by the agent.
