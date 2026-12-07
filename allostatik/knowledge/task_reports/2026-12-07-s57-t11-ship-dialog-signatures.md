# s57-t11 — ship the two dialog signatures (follows s57-t6, STOPPED)

**Status:** DONE

**In one paragraph:** s57-t6's follow-up commit landed as-is. The "Load track" and "Track not found" signatures now ship in `traxgen/data/refused_screens/`, so every load refuses those dialogs when they are still on screen after the load.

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

- **What happened:** cherry-picked `88b8b3c` (s57-t6's branch `s57-t6-signatures`) onto main as `006a479`; ran the three affected test files, then the full suite.
- **What changed:** `traxgen/data/refused_screens/load_track.png` and `track_not_found.png` (moved from `tests/fixtures/frames/refused/`), `tests/test_refused_screens.py`, `tests/test_load_course.py`.
- **Evidence:** `73 passed in 1.19s` (refused screens, load, menu wait). Full suite on main: `3 failed, 1784 passed, 1 deselected in 562.09s`; the three are the corpus-pin tests s57-t9 owns (`test_corpus_level_plus_one_...`, `test_corpus_the_last_five_...`, `test_the_corpus_rails_one_past_onto_a_level_...`). `s57-t11: in scope -- 4 files changed since open commit b8b939f, all declared`.
- **Decisions made inside the task:** none; the commit was taken unchanged.
- **For the record:** plan item 18: the "Load track" / "Track not found" dialogs and the menu-wait timeout frame are done (s57-t6, t11); what remains of item 18 is nothing on its list.
- **Friction:** s57-t6 hit it first: a task that adds a refused screen must declare `traxgen/data/refused_screens/`.
- **Next:** none.
