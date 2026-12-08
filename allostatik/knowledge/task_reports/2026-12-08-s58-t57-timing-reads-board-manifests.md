# s58-t57 — piece_timing reads every board manifest

**Status:** DONE

**In one paragraph:** `piece_timing` now finds the courses of 10 more played runs. The 11th, the control KN6F459ZR3, has no course file, so it stays out.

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

- **What happened:** I added a `course_index` to `scripts/piece_timing.py` that wraps the old one and also reads three more shapes: a "boards" list, "pairs" with a "with" and "without" entry, and one top-level object. A course is taken only if its bytes match the manifest's sha256. The first course found for a code stands, so no run is counted twice.
- **What changed:** `scripts/piece_timing.py` (new `_board_entries` and `course_index`), `tests/test_piece_timing.py` (one test with all three shapes and a bad hash).
- **Evidence:** Over the real `screenshots/`: codes in the index 215 -> 225; runs with a known course 206 -> 216 (new: 5OX8JSAB65, 5WJPCP7SHX, CZOMTA9ZEM, EC5F4HNDRB, MDMUDDFDQT, PB4SYG47BG, PIY8D8HQN4, QUQF9P52HG, YLEIFEK4QW, with one code having two runs). After the change the trail timer fits 50 runs and 16 are left out for "no known course"; the stop-square timer fits 57 with 8 left out. Tests: 77 passed. Ruff clean. task_check: `s58-t57: in scope -- 3 files changed since open commit ee32289, all declared`
- **Decisions made inside the task:** `course_index` is in `analyze_run_times.py`, outside my scope, so I wrapped it in `piece_timing.py` instead of editing it. A single-object manifest with no "file" key uses the file beside it with a .course suffix, which the sha256 then checks.
- **For the record:** The same fix belongs in `analyze_run_times.course_index` if other scripts need it; `piece_timing` is the only one fixed here. The control KN6F459ZR3 can be rebuilt with `generate_minimal()` but I did not add that.
- **Friction:** none.
- **Next:** rerun the timing fit with the new runs.
