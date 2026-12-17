# s59-t20 — the old sweep campaigns load courses by share link

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Move the campaigns that still load by typed code onto `by_link=True` (plan.md item 16, its last open piece; D094's trigger), so every render path uses the one load the harness guards (D102).
- **Scope:** `scripts/sweep_side_hex_rot.py`, `scripts/sweep_starter_rotation.py`, `scripts/sweep_goal_rotation.py`, `scripts/sweep_parity_model.py`, `scripts/probe_plate_boundary.py`, `scripts/probe_plate_membership.py`, `tests/test_sweep_starter_rotation.py`, `tests/test_sweep_goal_rotation.py`, `tests/test_sweep_parity_model.py`, `tests/test_run_sweep_queue.py`
- **Budget:** 60 minutes, no renders; tests at `-n 1`.
- **Done check:**
  1. *Step:* pass `by_link=True` where each campaign calls the render; keep a way to choose the typed route if one exists today.
  2. *True after:* no campaign calls the render without `by_link=True`; their tests pin it.
  3. *Miss cases:* a campaign missed; a test that fakes the render ignores the argument.
  4. *Reads:* `grep -n render_course scripts/*.py`; plan.md item 16; D094.
  5. *Check:* a grep shows every campaign render call with `by_link=True`, and the scope's tests pass at `-n 1`; the first live sweep proves it (not this task).
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
