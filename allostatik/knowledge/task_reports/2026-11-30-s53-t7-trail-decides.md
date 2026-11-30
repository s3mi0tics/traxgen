# s53-t7 — the trail decides whether a marble finished

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** on a course on the standard square, `render_course` judges the finish by where each trail ends, read from the course's own file; the celebration check stays as a second opinion, shown beside it, and decides only where the trail cannot be read (Colby, s53).
- **Scope:** `traxgen/trail.py` (new), `tests/test_trail.py` (new), `scripts/read_trail_ends.py`, `tests/test_read_trail_ends.py`, `traxgen/android.py`, `scripts/render_course.py`, `tests/test_render_finish.py`, `tests/test_render_course_script.py`.
- **Budget:** 60 minutes, one `--fresh` render.
- **Done check:**
  1. *Step:* move the trail reader's core from `scripts/read_trail_ends.py` into `traxgen/trail.py`; add the goal squares from a parsed course (only on the standard square at its usual place, goal kinds GOAL_RAIL and GOAL_BASIN, else "can't read"); a trail verdict; `render_course(course=...)` and `--course FILE`; one finish line that names its source, and the burst beside it.
  2. *True after:* with `--course` on a standard-square course, the printed finish is the trail's; a trail ending away from every goal reads not finished even when the burst says finished; no trail reads unjudged, not a miss; off the standard square, or without `--course`, the burst decides and says it is a guess; `read_trail_ends` still runs.
  3. *Miss cases:* the trail is computed and printed but the burst still decides; a course on another board gets the standard square's screen map and a confident wrong answer; a run that left no trail (#24) reads as a miss; the live proof passes on a course whose burst agrees anyway, so the trail never had to decide.
  4. *Reads:* the tests under `uv run pytest`; the saved frames of `X6XXWZV7FS/run_2` (burst said not finished, trail in goal) through the new code; one live `render_course X6XXWZV7FS --fresh --detect-finish --course <file>`, the file rebuilt from `routes.json` and checked against its recorded sha256.
  5. *Check:* the suite passes; on `X6XXWZV7FS/run_2`'s saved frames the new code says finished by trail where the burst says not finished; the live run prints a trail finish line; each miss case has a test that fails if it happens.
- **Outcomes declared before any live run:** `X6XXWZV7FS` live: placement active, trail finished (end within ~30 px of goal (-4, 2)); the burst's reading either way.
