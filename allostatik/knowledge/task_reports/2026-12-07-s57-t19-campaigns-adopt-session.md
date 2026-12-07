# s57-t19 — campaign scripts adopt emulator.session() and the main-menu wait (plan item 16)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** The campaign scripts stop resetting the app with `reset_to_main_menu()` plus a fixed `SETTLE_SECONDS` sleep and use `emulator.session()` and `wait_for_main_menu` like `render_course --fresh`, logging each run's menu arrival and recording `app_version` in their sidecars.
- **Scope:** scripts/run_sweep_queue.py,scripts/probe_plate_membership.py,scripts/probe_half_hole.py,scripts/probe_plate_boundary.py,scripts/probe_share_link.py,scripts/sweep_goal_rotation.py,scripts/sweep_starter_rotation.py,scripts/sweep_parity_model.py,scripts/sweep_side_hex_rot.py,tests/test_run_sweep_queue.py,tests/test_probe_plate_membership.py,tests/test_probe_half_hole.py,tests/test_probe_plate_boundary.py,tests/test_sweep_goal_rotation.py,tests/test_sweep_starter_rotation.py,tests/test_sweep_parity_model.py
- **Budget:** 3 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* no `SETTLE_SECONDS` sleep left in the scoped scripts; each campaign's reset goes through `wait_for_main_menu` (bounded, refuses an unreadable or wrong screen); each sidecar row carries the menu arrival and `app_version`; old sidecars still resume; tests with the existing fakes cover the new reset path and a menu-wait failure mid-campaign.
  3. *Miss cases:* a campaign that now boots its own emulator inside a queue that already holds one (`run_sweep_queue` runs several); a resume path broken for sidecars written before this change; a fixed sleep moved rather than removed; `probe_finish_frames.py` or `preflight.py` changed (out of scope: they already wait for the menu or do not reset).
  4. *Reads:* plan item 16, D072, D084, D085, `scripts/emulator.py` (`session()`), `traxgen/android.py` (`wait_for_main_menu`, `read_app_version`), `scripts/render_course.py` as the model, each campaign's tests.
  5. *Check:* `grep -n SETTLE_SECONDS` over the scoped scripts shows no sleep, the tests for the new path and for resuming an old sidecar pass, and the full suite is green.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
