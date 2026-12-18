# s59-t27 — render_course's sidecar keeps the bucket marks; occlusion_census reads trail.LEVEL_RADIUS

**Status:** open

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
