# s57-t12 — name the play-button reading for what it measures (plan item 21)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Rename the play-button reading from 'validity' to 'placement' in code (flags, result fields, functions, docstrings), keeping 'valid' for a course that passes placement and finish (#57, D092), without breaking any sidecar or manifest already on disk.
- **Scope:** traxgen/android.py,traxgen/graph.py,scripts/render_door.py,scripts/render_course.py,scripts/sweep_side_hex_rot.py,scripts/probe_rails.py,scripts/calibrate_frame_guard.py,scripts/rail_board.py,scripts/sweep_parity_model.py,scripts/probe_half_hole.py,scripts/sweep_goal_rotation.py,scripts/probe_plate_boundary.py,scripts/rail_landings.py,scripts/probe_finish_frames.py,scripts/finish_record.py,scripts/deliver.py,scripts/probe_plate_membership.py,scripts/sweep_starter_rotation.py,scripts/mutation_specs/s30_half_hole_fixtures.py,tests/test_probe_half_hole.py,tests/test_sweep_starter_rotation.py,tests/test_refused_screens.py,tests/test_render_door.py,tests/test_probe_plate_boundary.py,tests/test_probe_plate_membership.py,tests/test_frame_guard.py,tests/test_sweep_parity_model.py,tests/test_render_course_script.py,tests/test_deliver.py,tests/test_graph.py,tests/test_render_finish.py,tests/test_sweep_goal_rotation.py,tests/test_android_foreground.py,tests/test_android_polling.py,tests/test_load_course.py,tests/test_main_menu_wait.py,tests/test_emulator_session.py
- **Budget:** 3 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `grep -rIi validity` over the scope finds only (a) back-compat readers of old on-disk keys and a deprecated `--detect-validity` alias, each commented as such, and (b) uses that mean schema validity, not the play button; the full suite passes.
  3. *Miss cases:* an old sidecar or manifest on disk no longer reads (e.g. `validity` keys in screenshots/*/ JSON); the render door's request/response protocol changed without the Mac-side checkout being considered (it is updated only by a human, D090); `validator.py`'s schema-validity uses renamed by mistake; `scripts/height_pieces.py` touched (s57-t10 owns it).
  4. *Reads:* `grep -rIc --include='*.py' -i validity traxgen scripts tests`; every JSON under `screenshots/` carrying a `validity` key (count them); plan item 21; #57 and D092 in the record.
  5. *Check:* the before/after grep counts per file, the count of on-disk JSON files with a `validity` key and a test that one such old file still reads, and the full suite line.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
