# s59-t41 — every reader places a basin where it is drawn (s59-t39's review, low findings)

**Status:** open

## Open (written before the work)

- **Goal:** Finish s59-t39's change everywhere a basin's screen point is read, per its reviewer: `trail.goals_under_level` and the hidden-goal test use `BASIN_SCREEN` (trail.py ~486-492, ~511); `scripts/race_result.py`, `scripts/read_trail_ends.py`, `scripts/occlusion_census.py` and the five probe judges s59-t39's report lists read basins the same way, through one shared function rather than copies; stale comments (`IN_GOAL_PX`'s 'GOAL_BASIN 26-32 px', the '20-23 px' offset that holds only near the E corner: 9.4-24.7 px across the board) say what was measured; the frames test stops reading every `run_N` folder (pin the three runs it was written from).
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `scripts/race_result.py`, `tests/test_race_result.py`, `scripts/read_trail_ends.py`, `tests/test_read_trail_ends.py`, `scripts/occlusion_census.py`, `tests/test_occlusion_census.py`, `scripts/probe_threeway_rail.py`, `scripts/probe_spiral_height.py`, `scripts/probe_pillar_curve.py`, `scripts/plan_unknowns.py`, `scripts/probe_hidden_miss.py`, `tests/test_probe_threeway_rail.py`, `tests/test_probe_spiral_height.py`, `tests/test_probe_pillar_curve.py`, `tests/test_plan_unknowns.py`, `tests/test_probe_hidden_miss.py`
- **Budget:** 90 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* one function gives a goal's screen point by kind; every reader above calls it; tests; re-run each probe judge on today's saved runs and `eval_hidden_miss --all` before and after.
  2. *True after:* every judge's verdicts on today's runs (night folders 20261218-120339 and 20261218-131709) are unchanged except where a basin point moves a reading, each such change listed; no labelled miss moves; `occlusion_census --no-search` output diffed and every change explained.
  3. *Miss cases:* a copy of BASIN_SCREEN in a second file; a probe judge left on the old point; a changed verdict not listed.
  4. *Reads:* s59-t39's report (its For the record) and its reviewer's four low findings (in this report's Close); `traxgen/trail.py`.
  5. *Check:* affected tests pass with `-n 1`; before/after outputs diffed and quoted.
