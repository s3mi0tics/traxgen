# s58-t7 — item 16: campaign helpers into emulator.py, test_graph off scripts/

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Move `start_campaign` and `_arrival_record` into `scripts/emulator.py`, and stop `tests/test_graph.py` importing from `scripts/` (plan item 16's leftovers).
- **Scope:** `scripts/emulator.py`, `scripts/render_course.py`, `scripts/sweep_starter_rotation.py`, `scripts/probe_half_hole.py`, `scripts/probe_plate_boundary.py`, `scripts/probe_plate_membership.py`, `scripts/probe_share_link.py`, `scripts/sweep_goal_rotation.py`, `scripts/sweep_parity_model.py`, `tests/test_graph.py`, `tests/test_sweep_starter_rotation.py`, `tests/test_probe_plate_boundary.py`, `tests/test_emulator_session.py`, `tests/test_render_course_script.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* move the two helpers, update every caller in one go, and move test_graph's script-dependent tests next to the scripts they test.
  2. *True after:* the helpers are defined only in `scripts/emulator.py`; `grep -n "from scripts" tests/test_graph.py` prints nothing; the moved tests still run.
  3. *Miss cases:* a caller left importing the old name; a test deleted rather than moved; a shim left behind in the old place.
  4. *Reads:* `grep` over `scripts/` and `tests/`, and the full suite.
  5. *Check:* the grep for each old definition finds only `scripts/emulator.py`, the test count is unchanged or higher, and the full suite passes.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
