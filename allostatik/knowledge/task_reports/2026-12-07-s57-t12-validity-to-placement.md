# s57-t12 — name the play-button reading for what it measures (plan item 21)

**Status:** DONE

**In one paragraph:** The play button's reading is called `placement` in code now: the `RenderResult` field, the `render_course(detect_placement=...)` keyword, the `--detect-placement` flag, every campaign script's cell field and the keys they write. Old records still read. `android.placement_of(record)` takes the new key and falls back to `validity`, and every reader of an on-disk record uses it. `--detect-validity` stays as a deprecated alias. The render door still passes `--detect-validity` and writes both keys, so a Mac-side checkout of either age works (D090).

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

- **What happened:** A mechanical rename of `validity` to `placement` across the 31 files that carried it, then a hand pass. The hand pass made every reader of an on-disk record accept the old key, kept the flag as an alias, kept the render door compatible both ways, and put back the uses that do not mean the play button.
- **What changed:**
  - `traxgen/android.py`: `RenderResult.placement`; `render_course(detect_placement=)`; new `placement_of(record, key="placement")` and the two key constants; the triangle's docstring says placed legally, not valid.
  - `scripts/render_course.py`: `--detect-placement`, with `--detect-validity` as a deprecated alias (same `dest`). The JSON sidecar's field is `detect_placement`. No sidecar on disk carries `detect_validity` (0 files), so nothing old needs it.
  - `scripts/render_door.py`: `Result.placement`. `from_json` reads `validity` when `placement` is absent. The result file carries both keys. `render_argv` still passes `--detect-validity`, because the render checkout may predate the new flag.
  - Readers via `placement_of`: `deliver.grade_control`, the `--resume` loaders in `sweep_goal_rotation` and `sweep_starter_rotation`, the judge lines in `probe_rails`, `rail_board`, `rail_landings`.
  - Writers now write `placement` (frames.json in `probe_finish_frames` and `deliver`, `finish_record`, the sweep and probe sidecars, `final_control_placement`).
  - The rest of the scope: identifiers, prose and tests renamed. `mutation_specs/s30_half_hole_fixtures.py` follows `probe_half_hole`'s renamed inner function.
  - Tests added: an old sweep sidecar with a `validity` key resumes (`test_resume_reads_a_sidecar_written_before_the_rename`); `placement_of` on new, old, both and bad records; the door writes both keys, reads an old watcher's result, and its argv parses in `render_course`; both flag names parse. `test_graph` and `test_probe_half_hole` read the committed fixtures (old `validity` keys) through `placement_of`, which is a real old file read on every run.
- **Evidence:**
  - Before, `grep -rIc -i validity` over `traxgen scripts tests` (.py): 265 lines in 34 files. After: 33 lines in 13 files. Of those, `validator.py` (4) and `probe_plate_boundary.py` (1, "address validity") are schema or address validity; `graph.py` and `test_graph.py` (1 each) say "invalidity" of off-footprint cells; `height_pieces.py` (2) is out of scope. Every other line is a back-compat key, the deprecated alias, a comment naming the old name, or a test of them.
  - On disk: 224 JSON files under `screenshots/` carry a `"validity"` key (537 occurrences, plus 9 `final_control_validity`). 0 carry `detect_validity`. The three committed fixtures under `tests/fixtures/` also carry it and still read.
  - Suite: `1805 passed, 1 deselected in 473.02s (0:07:53)`.
  - ruff: all checks passed on every touched file.
  - `s57-t12: in scope -- 34 files changed since open commit 8249eb0, all declared`
- **Decisions made inside the task:**
  - One reader helper, `placement_of`, in `android.py` beside `RenderResult`, rather than a key check in each script.
  - `render_door.py` keeps its own `OLD_PLACEMENT_KEY` rather than importing `traxgen.android`: it imported nothing from the package before, and the boundary stays small.
  - The door writes both keys and passes the old flag. The watcher may run from the updated repo while `--checkout` points at the human-updated copy, so the argv has to work on an older `render_course`.
  - The library keyword (`detect_validity`) got no alias: every caller is in this repo and was renamed.
  - `graph.py`'s one use ("cell invalidity") is left: it is about off-footprint cells, not the triangle's name.
- **For the record:**
  - `plan.md` item 21: done in s57-t12. The code says `placement` for the triangle; on-disk records keep `validity` and read through `android.placement_of`; `--detect-validity` is a deprecated alias.
  - `knowledge/environment.md` names `--detect-validity` in its render command lines; they still work, and should say `--detect-placement` next time it is edited. Same for `docs/refs/android-automation.md` (out of scope here).
  - `scripts/height_pieces.py` lines 276-277 read `meta.get('validity')` from frames.json. New frames.json files say `placement`, so those two lines will print `placement None` for runs written after this task. A one-line follow-up: `placement_of(meta)`.
- **Friction:** None in the routine. Other s57 tasks (t5 render-course sidecar, t6 refused dialogs) touch `render_course.py` and `android.py`; a merge may conflict on the renamed names.
- **Next:** the `height_pieces.py` follow-up above, once s57-t10's edits are merged.
