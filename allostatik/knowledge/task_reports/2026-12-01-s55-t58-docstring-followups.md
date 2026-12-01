# s55-t58 — s55-t47's out-of-scope notes: two scripts' docstrings and test_layout's still describe the control check as it was before build_variant delegated.

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Update those three docstrings to what the check now catches. Third wave of parallel work after Colby's "use it all".
- **Scope:** scripts/sweep_goal_rotation.py, scripts/probe_plate_membership.py, tests/test_layout.py.
- **Budget:** 15 minutes.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* The three docstrings match s55-t47's behaviour; no code change.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.
