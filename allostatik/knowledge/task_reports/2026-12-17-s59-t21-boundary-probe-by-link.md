# s59-t21 — the plate-boundary probe loads by share link too

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Finish what s59-t20 held back: `probe_plate_boundary`'s `render_arm` (and `probe_half_hole`, which renders through it) loads by share link, with its test's fake taught the link dialog, so every campaign is on the guarded link load.
- **Scope:** `scripts/probe_plate_boundary.py`, `tests/test_probe_plate_boundary.py`, `tests/test_sweep_starter_rotation.py`
- **Budget:** 30 minutes, no renders; tests at `-n 1`.
- **Done check:**
  1. *Step:* two commits that each stay green: the fake's link-dialog phase (s59-t20's report, *Next*, and its scratch check), then `by_link=True` in `render_arm` with the xfail marker removed.
  2. *True after:* no campaign calls the render without `by_link=True`; the source check passes with no xfail.
  3. *Miss cases:* the fake taught to pass whatever it is asked; the xfail left in.
  4. *Reads:* s59-t20's report; `/private/tmp/claude-501/s/526551741206/scratchpad/boundary_link_check/test_boundary_link.py`.
  5. *Check:* the scope's tests and `tests/test_probe_half_hole.py` pass at `-n 1` with no xfail.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
