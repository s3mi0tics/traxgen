# s59-t27 — render_course's sidecar keeps the bucket marks; occlusion_census reads trail.LEVEL_RADIUS

**Status:** DONE

**In one paragraph:** A `render_course` sidecar now records the *goal hidden* and *switch, one marble* marks beside its label, under the same keys deliver writes (`goal_hidden`, `switch_one_marble`). It reads them the way `deliver.judge` does: the goal mark from the label, the switch mark from the track rules' verdict. So `night_coverage.marks_of` reads a sidecar's finish record the same way it reads a deliver row. `occlusion_census` drops its own copy of the level radii and uses `trail.LEVEL_RADIUS`. Its `--no-search` output is byte-identical before and after.

## Open (written before the work)

- **Goal:** Fix two broken windows named in s59-t3 and the morning report: `render_course`'s JSON sidecar records the *goal hidden* and *switch, one marble* marks beside its label, and `scripts/occlusion_census.py` uses `trail.LEVEL_RADIUS` instead of its own copy.
- **Scope:** `scripts/render_course.py`, `tests/test_render_course_script.py`, `scripts/occlusion_census.py`, `tests/test_occlusion_census.py`
- **Budget:** 90 minutes; no renders, no uploads; tests with `-n 1` (a night is running on the emulator).
- **Done check:**
  1. *Step:* add the two marks to `render_course._finish_record` (or wherever the label is written) and drop `occlusion_census.LEVEL_RADIUS`; tests.
  2. *True after:* a sidecar for a goal-hidden run carries `goal_hidden: true`; one for a switch-one-marble course carries that mark; other sidecars carry both as false; occlusion_census's numbers are unchanged.
  3. *Miss cases:* the mark is read from a different place than `deliver` reads it, so the two disagree on one run; a missing key in an old sidecar breaks a reader; occlusion_census's output changes.
  4. *Reads:* `scripts/render_course.py`, `deliver.judge` (how deliver gets the same marks), `trail.RunLabel`, `TrackVerdict.switch_one_marble`, `occlusion_census`.
  5. *Check:* affected tests pass with `-n 1`; `occlusion_census --no-search` output identical before and after (diff quoted).

## Close

- **What happened:**
  - `_finish_record` used to get its label from `_label`, which ran the track rules inside it and threw the verdict away. It now runs the same four steps as `deliver.judge`: read the trail, decide the finish, check the course, label the run. One rules verdict feeds both the label and the switch mark, so they cannot disagree. This also stops `_finish_record` reading the two frames twice.
  - The keys are `night_coverage.GOAL_HIDDEN` and `SWITCH_ONE_MARBLE`, imported, so a sidecar and a deliver row use the same names.
  - Five new tests drive `render_course.main` with a faked render and blank frames, through the real trail reader and checker. They use E6YBPSFZ9B's route (goal under a level, from `tests/test_trail.py`) and s59-t13's switch route (from `tests/test_deliver.py`). All five fail with the old `render_course.py` and pass with the new one.
  - `occlusion_census` now uses `trail.LEVEL_RADIUS`. Its `LayerKind` import went with the copy.
- **What changed:** `scripts/render_course.py`, `tests/test_render_course_script.py`, `scripts/occlusion_census.py`. `tests/test_occlusion_census.py` did not need a change.
- **Evidence:**
  - `s59-t27: in scope -- 3 files changed since open commit 640b74a, all declared` (before this report).
  - Affected tests (`affected_tests --base 640b74a`, 8 files), `-n 1`: `206 passed in 82.70s`.
  - The five new tests against the stashed old `render_course.py`: `5 failed, 32 deselected`.
  - `occlusion_census --no-search`, before (old code) and after, saved to `/private/tmp/claude-501/s/526551741206/scratchpad/t27-before.txt` and `t27-after.txt`: `diff` exits 0, both 7,326 bytes. The run read 213 runs and found 24 hidden goals, all 24 hidden at least partly by a level, so the radius was in use.
  - After a whitespace fix in the test file: `tests/test_render_course_script.py` and `tests/test_occlusion_census.py`, `-n 1`: `53 passed in 15.02s`.
  - `ruff check` on the three files: all checks passed.
- **Decisions made inside the task:**
  - Without a course file, `switch_one_marble` is `null`, not `false`. No rules ran, so `false` would claim the course was checked and found unmarked. Every reader so far (`marks_of`) treats `null` as unmarked. This departs from the open half's "other sidecars carry both as false" for that one case only.
  - `_label` stays, used only by the `label:` line on stderr. That line does not print the marks; deliver prints them on stdout, `render_course` does not yet.
  - The new tests import their courses from `tests/test_trail.py` and `tests/test_deliver.py` rather than copy them, as `test_switch_guard_census.py` and `test_probe_plate_boundary.py` already import from other test files.
- **For the record:**
  - `render_course`'s sidecar `finish` record carries `goal_hidden` and `switch_one_marble` from s59-t27; older sidecars lack both keys and read as unmarked through `marks_of` or `.get`. `SIDECAR_VERSION` stays 1.
  - Broken window, out of this task's scope: `traxgen/trail.py`'s comment above `LEVEL_RADIUS` still says "`scripts/occlusion_census.py` keeps its own copy." That is now false.
- **Friction:** None with the routine. `occlusion_census --no-search` took about 3.5 minutes per run here, the first one including a fresh worktree venv build.
- **Next:**
  - A one-line task in `traxgen/trail.py`: drop the stale "keeps its own copy" sentence.
  - Optional: print the marks on `render_course`'s `label:` line, as deliver does on its hand-out lines (`night_coverage.mark_words`).
