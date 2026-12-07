# s57-t11 — ship the two dialog signatures (follows s57-t6, STOPPED)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Land s57-t6's follow-up commit `88b8b3c`: the "Load track" and "Track not found" signatures move into `traxgen/data/refused_screens/`, so `default_refused_screens()` ships them, and the tests point at the shipped set.
- **Scope:** traxgen/data/refused_screens/,tests/fixtures/frames/,tests/test_refused_screens.py,tests/test_load_course.py
- **Budget:** 20 minutes, no renders.
- **Done check:**
  1. *Step:* cherry-pick `88b8b3c`, run the tests.
  2. *True after:* `default_refused_screens()` returns build_tutorial, load_track and track_not_found; the refused-screen, load and menu-wait tests and the full suite pass, apart from the three corpus-pin tests s57-t9 owns.
  3. *Miss cases:* the PNGs moved but the loader still reads two names; a test passing because it builds its own set instead of the shipped one.
  4. *Reads:* the cherry-picked diff, `pytest` output.
  5. *Check:* a test that asserts the shipped set's three names passes, and the full suite line.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
