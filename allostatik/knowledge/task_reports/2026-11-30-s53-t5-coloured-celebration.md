# s53-t5 — the finish check sees the coloured celebration

**Status:** DONE

**In one paragraph:** The finish check now reads the app's second celebration, the pastel fireworks `X6XXWZV7FS` threw in s52-t20, as a finish. Lowering the white cut did not work: it merged neighbouring white stars into blobs (`6ZX7WEFRTJ` fell from 89 sparkles to 19), and a pastel band alone left too thin a margin (6-7 against 3-4). What both celebrations share is light that comes and goes: pixels brighter than before play in some frame and not in the last, where the trail stays. That count separates every labelled run on disk, finishes 8,950 to 60,677 against misses and switch boards at 2,564 or less. `judge_finish` now says finished on 6 sparkles **or** 5,000 such pixels. Mid-task Colby said the sparkles were never a good indicator, and that he had said so before (s49, item 24). He is right: this still reads a decoration, not where the marble went. So this is a second opinion only; the deciding signal moves to the trail (his choice), and the phone's log gets one look first (s53-t6).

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

## Close

- **What happened:** three measurements over every saved run (white cut swept, a pastel band, light that comes and goes), then the third built into `judge_finish` as `peak_glow`, with `FINISH_GLOW_MIN_PIXELS = 5000` and `GLOW_MIN_RISE = 30`. `FinishReading` gained `peak_glow`; the reason for a miss is now `no burst`. 21 runs added to `LABELLED` from the s47-s52 reports; `OGIVHBFRK7/run_1` left out on purpose (it finished, frames 2 s apart, no burst caught: a case for the trail).
- **What changed:** `traxgen/android.py`, `tests/test_finish_burst.py`.
- **Evidence:** `s53-t5: in scope -- 2 files changed since open commit 1b76f96, all declared`. Full suite 1297 passed, 1 deselected; `test_finish_burst.py` 64 passed, 0 skipped. Mutation: the glow threshold set to 10^9 fails 3 tests (the synthetic glow, the glow threshold, `X6XXWZV7FS`). Ruff clean on the test file; `android.py` keeps its old N818.
- **Per run (white sparkles / glow px), the labelled finishes:** `X6XXWZV7FS` 1 / 15,690 (was not_finished); `5O3ZSS2LTE` 33 / 14,686; `K755C9FBKM` 34 / 14,660; `NXRDV4EKOK` 24 / 14,102; `QO4BBHN94B` 28 / 8,950; `6ZX7WEFRTJ` 89 / 44,310; `DLYQPCH46H/run_4` 32 / 12,417; `OGIVHBFRK7/run_2` 167 / 60,677; `KN6F459ZR3` 33 / 16,860; `KN6F459ZR3_s41` 24 / 17,632; `PROBOOK12` 30 / 13,357; `THIIEUH35Z` 18 / 21,394; `TKLKNFJGT3` 102 / 35,512. Highest non-finish glow: `54TI3KWGTH` 2,564, `Q7AE2SM7MC` 2,311 (switch boards). No label changed but `X6XXWZV7FS`'s.
- **Decisions made inside the task:** add a second count rather than replace the sparkle count (D105 stays; either decides); light that is still there in the last frame is not counted, so a trail never reads as a burst.
- **For the record:** `decisions.md`: the finish check reads either celebration (sparkles or glow), as a second opinion; the deciding finish signal is to be the trail (Colby, s53). `observations.md`: Colby's s49 skepticism about the sparkles was recorded as item 24 and then not acted on for four sessions while the sparkle check kept being extended -- a recorded doubt with no trigger that fired. `plan.md` item 24: (b) becomes the main check, not the backup.
- **Friction:** none in the routine.
- **Next:** s53-t6, the phone's log around a finish and a miss. Also owed: `render_course`, `probe_finish_frames` and `finish_record` print sparkles but not glow.
