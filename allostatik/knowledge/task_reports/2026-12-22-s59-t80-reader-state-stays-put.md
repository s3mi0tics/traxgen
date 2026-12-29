# s59-t80 — a script that points the trail reader at another map leaves the reader as it found it

**Status:** STOPPED, parked 2026-12-28 16:57. Colby parked it for the Allostatik upgrade ("ok lets park them for the update", 2026-12-28). Question for s60: resume it?

## Open (written before the work)

- **Goal:** scripts/score_trail_maps.use_map reloads traxgen.trail and sets its module values (IN_GOAL_PX, RAISE_PX, COLUMN_PX, and ring_board.STANDARD_SQUARE_SCREEN), and scripts/measure_goal_points.collect then sets IN_GOAL_PX to infinity. Nothing puts them back. So any test or script that calls either changes the reader for everything that runs after it in the same process: with the suite's workers, a later test file can be graded by a reader whose in-goal cut is infinite, and a reload also replaces the reader's classes and enum values under code that imported the old ones (found by the s59-t74 builder, 2026-12-22). The reader is the project's grader, so its tests must not depend on which file ran before them. Make both calls restore what they changed, and make the suite notice if anything leaves the reader changed.
- **Scope:** `scripts/score_trail_maps.py`, `tests/test_score_trail_maps.py`, `scripts/measure_goal_points.py`, `tests/test_measure_goal_points.py`, `tests/conftest.py`
- **Budget:** 90 minutes; no emulator, no uploads, no network; at most two niced processes at a time
- **Done check:**
  1. *Step:* use_map and collect change the reader only for the length of the work that asked (a context manager, or a reader value passed in, whichever is the smaller honest change), and afterwards traxgen.trail is the same module object with the same values, classes and enum members as before, and ring_board.STANDARD_SQUARE_SCREEN is what it was; tests/conftest.py gains a check that fails any test which leaves the reader's module values changed, naming the test; traxgen/trail.py is not edited
  2. *True after:* a test calls each script's map-changing path and then asserts trail.IN_GOAL_PX, RAISE_PX, COLUMN_PX, the identity of trail.FinishLabel and of the module, and ring_board.STANDARD_SQUARE_SCREEN are as before; the conftest check fails a planted test that sets trail.IN_GOAL_PX and passes when the planted line is removed; score_trail_maps' and measure_goal_points' printed tables over the saved runs are byte for byte what they were before the change; the whole suite passes in one process (-n 0) and in the default parallel mode
  3. *Miss cases:* the tables changing (the scripts must still score under each map exactly as before); the conftest check made session-wide and silent (it must name the test that leaked); a restore that puts back values but leaves a reloaded module or new enum objects behind; the check slowing the suite noticeably (measure the suite's time before and after); a test already leaking state today left unreported (run the new check against main's tests first and list every leak it finds)
  4. *Reads:* scripts/score_trail_maps.py lines 200 to 290; scripts/measure_goal_points.py lines 160 to 200; every caller of use_map, score and collect in scripts/ and tests/; tests/conftest.py; traxgen/trail.py's module-level values (read, not changed); scripts/ring_board.py's STANDARD_SQUARE_SCREEN
  5. *Check:* the new tests pass; the full suite passes with -n 0 and with the default workers, with times before and after; the two scripts' output diffed before and after (empty); the list of leaks the check found on main's tests; ruff check . passes; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run

## Parked (the lead, 2026-12-28 16:57)

The builder was cut off by the usage limit on 2026-12-23 and never wrote a close half. This section is the lead's.

- **Built on this branch** (last commit `aaa57c1`, tree clean, `task_check` in scope, 7 files): `use_map` and `collect` restore the trail reader; `tests/conftest.py` gains a per-test check that a test leaves the reader as it found it.
- **Not done:** the single-process whole-suite run had just started; the full before-and-after `measure_goal_points` comparison on a quiet Mac was never run.
- **Disputed, for the record:** the lead told Colby a full `measure_goal_points` run never finishes; the builder inferred about 13 CPU minutes by scaling from 77 s over a tenth of the runs. Neither is a measured full run.
- **To resume:** a new task naming this one; run the suite with `-n 0` and the full comparison before any merge.

### For the record

- s59-t80 is unmerged and unverified as a whole; `measure_goal_points`' full run time is disputed, not measured.
