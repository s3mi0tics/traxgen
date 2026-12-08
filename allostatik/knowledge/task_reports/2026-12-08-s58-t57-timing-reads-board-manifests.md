# s58-t57 — piece_timing reads every board manifest

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** s58-t52 found 11 played runs that `piece_timing` reads as "no known course" because their manifests store courses under `boards`, `pairs` or a single object; teach `course_index` those shapes so the fit sees every run with a known course.
- **Scope:** `scripts/piece_timing.py`, `tests/test_piece_timing.py`.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* read the manifest shapes s58-t52 listed; count runs found before and after.
  2. *True after:* the 11 runs are matched to their courses (or each one left out says why).
  3. *Miss cases:* a run matched to the wrong course (pin by sha256 where the manifest has one); a run counted twice.
  4. *Reads:* the manifests under `screenshots/` (switch_side2, small_level, threeway_rail, spiral_height, rail_limit, corpus_rails, race, level_miss), s58-t52's report.
  5. *Check:* a test pins one manifest of each shape, and the real run prints the before and after counts.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
