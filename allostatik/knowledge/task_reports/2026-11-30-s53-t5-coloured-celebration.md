# s53-t5 — the finish check sees the coloured celebration

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `judge_finish` reads `X6XXWZV7FS`'s pastel fireworks (s52-t20) as a finish, and every other labelled run on disk keeps its label, with the runs labelled since s49 added to the labelled set.
- **Scope:** `traxgen/android.py`, `tests/test_finish_burst.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* count sparkle-shaped spots of new bright colour, not only new near-white, and add the s49-s52 runs to `LABELLED` (labels from their task reports: s49-t5, s50-t2, s52-t20).
  2. *True after:* `X6XXWZV7FS` reads `finished`; every run in `LABELLED` reads its label; a synthetic pastel burst is a finish and a synthetic lever streak is still not.
  3. *Miss cases:* `X6XXWZV7FS` is added with a label that matches the old reading (`not_finished`); the threshold is loosened until a switch board or a miss reads finished; a run is quietly dropped from `LABELLED`; the labelled tests skip because the frames are missing, so they pass without reading anything.
  4. *Reads:* the saved frames under `screenshots/finish_frames/`, the task reports that label them, and the full `uv run pytest` run with its skip count.
  5. *Check:* the full suite passes with no `test_labelled_run` skipped, `X6XXWZV7FS` labelled `FINISHED`, and the report lists each labelled run's old and new sparkle count.
- **Outcomes declared before any live run:** none, because there is no live run.
