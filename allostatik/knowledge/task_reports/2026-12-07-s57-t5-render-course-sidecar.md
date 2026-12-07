# s57-t5 — render_course writes a JSON sidecar (plan item 16, part)

**Status:** DONE

**In one paragraph:** `scripts/render_course.py` now writes `<name>.json` beside its screenshot on every run that has a well-formed code. Failures write one too, and so does a bug that escapes the run. The sidecar holds the share code, the course file's path, sha256 and size, the app version, the play-button reading, the finish verdict with its source, every trail end and the burst, the menu arrivals, every failed attempt, timestamps, the exit code and why it failed. Its path is resolved from `--screenshot-dir` at the start, so the working directory does not move it. No renders; the tests use the existing fakes.

## Open (written before the work)

- **Goal:** `scripts/render_course.py` writes a JSON sidecar beside its frames for every run: share code, course sha256 when `--course` is given, `app_version`, play-button reading, finish verdict with its trail ends and burst, menu arrival, and exit code.
- **Scope:** scripts/render_course.py,tests/test_render_course_script.py,tests/test_render_finish.py
- **Budget:** 2 hours, no renders (tests use the existing fakes).
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* every exit path that has a code writes one sidecar, failures included; tests cover a pass, a refused screen and a finish run.
  3. *Miss cases:* a sidecar written only on success; a field the result already carries left out; the sidecar's path depending on the working directory.
  4. *Reads:* `scripts/render_course.py`, `traxgen/android.py`'s `RenderResult`, the tests' fakes.
  5. *Check:* the render_course test files passing, with one test per exit path that asserts the sidecar's fields.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** A `RunRecord` dataclass in the script collects the run as it goes. `_run` writes it on every exit, `try`/`except BaseException` included, so a bug still leaves its record (with `exit_code: null`) and is then re-raised. The menu arrivals come through the existing `on_menu` callback. Failed attempts come through a new `on_fail` hook on `_attempt`. The app version is read once per device, before the render, through `android.read_app_version`. A failed read is recorded in `app_version_error` and does not stop the run. The finish block re-uses `trail.decide_finish`, so the sidecar's verdict is the same one stderr prints.
- **Sidecar fields:** `code`, `name`, `route` (link/typed), `fresh`, `reset_first`, `detect_validity`, `detect_finish`, `started_at`, `finished_at` (UTC, ms), `course` {`path`, `sha256`, `bytes`} or null, `app_version`, `app_version_error`, `menu_arrivals` [{`elapsed`, `polls`, `distance`, `unreadable`, `line`}], `failed_attempts` [{`attempt`, `type`, `message`, `notes`, and `path`/`screen`/`distance`/`threshold` when the error carries them}], `screenshot`, `play_frames` [before, last], `play_button`, `finish` {`status`, `source`, `burst_disagrees`, `burst` {status, reason, frames, peak_sparkles, peak_glow, peak_new_white}, `trail` {finished, reason, ends [{pad, end, goal, distance_px, in_goal, pixels, heading}]} or null}, `control_problems`, `exit_code`, `failure`, `sidecar_version` (1), `not_exposed`.
- **Missing, because `traxgen/android.py` does not expose it (listed in every sidecar's `not_exposed`):** `tap_time` (when play was pressed), `frame_times` (when each play frame was taken), and the frame of a failed attempt other than a refused screen. `probe_finish_frames` records the first two; `RenderResult` would need them.
- **What changed:** `scripts/render_course.py`; `tests/test_render_course_script.py` (an autouse fixture that sends sidecars to `tmp_path` and fakes the version read, and 11 sidecar tests); `tests/test_render_finish.py` (a fixture for its CLI tests and 2 sidecar tests). This report.
- **Exit paths and their tests:** pass, 0 (`test_a_pass_writes_its_sidecar`); render failure after two tries, 3; a refused screen, 3; a retried pass, 0; emulator lifecycle failure, 1; an unreadable `--course`, 1 (hash recorded); a failed control, 4; an escaped bug, re-raised; a finish run read by trail, with the burst disagreeing; an unjudged run with no trail. Plus: a malformed code writes nothing, a failed version read is recorded, and the path does not follow the working directory.
- **Evidence:** Full suite: `1679 passed, 60 skipped, 1 deselected in 546.45s (0:09:06)`. Targeted: `tests/test_render_course_script.py tests/test_render_finish.py`, 53 passed. Ruff: all checks passed on the three files. `task_check`: `s57-t5: in scope -- 7 files changed since open commit 75580d0, all declared` (the 7 include the ledger and the t6 and t7 open commits' reports, which sit on this branch's base).
- **Decisions made inside the task:**
  - A malformed code writes no sidecar, because there is no code to record and the file name would come from whatever was typed.
  - An escaped bug still writes its sidecar, with `exit_code: null`, then re-raises.
  - The app version is read once per device, before the first attempt, not after the render. A device that dies mid-render still has its version recorded.
  - Under `--fresh`, an emulator that never came up leaves `app_version` and `app_version_error` both null, since no read was attempted.
  - A failed sidecar write is printed (`sidecar NOT saved: ...`) and does not change the exit code.
  - The sidecar is named after the screenshot's stem (`--name`, else `rendered_<code>`), so it sits beside `<name>.png`, `<name>_before_play.png` and `<name>_last.png`. Two runs with one name overwrite each other's sidecar, as they already overwrite each other's frames.
  - A refused screen's `path`, `screen`, `distance` and `threshold` go into its attempt record, because that distance is the threshold's calibration data.
- **For the record:**
  - plan.md item 16: "`render_course` writes no sidecar at all" is done (s57-t5). The script writes `<name>.json` beside its frames on every exit path, with `app_version`. What remains of item 16 is the campaigns adopting `session()`, and `tap_time`/`frame_times`, which need `RenderResult` to carry them.
  - #52 can close: a share code now lives in a file, not only in terminal output.
  - environment.md, s53 tools: `render_course` prints `sidecar saved: <path>`, and the sidecar is the place to read a run's verdict back.
- **Friction:** The worktree's guard refused a heredoc appended through Bash (`cat >> file <<EOF`) as "too complex to verify". Edit worked. The first full-suite run had to be stopped and restarted after a late code change.
- **Next:** A `RenderResult` field for `tap_time` and `frame_times` (an android.py task), so the sidecar's `not_exposed` list can shrink. Then the campaigns write the same record through `session()`.
