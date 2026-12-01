# s55-t38 — #43: the checker refuses what the app draws as an empty board

**Status:** DONE

**In one paragraph:** #43 is fixed. s55-t37's first-run course, which the app drew as an empty board, now reads UNMEASURED instead of VALID, for two reasons:

- **A tile on a pillar's top cell:** any tile on the level cell above a pillar reads UNMEASURED, checked first.
- **A rail end resolves to the tile on the layer it names.** Before this, a rail naming the baseplate at a cell holding a level piece above a CATCH was followed into the level piece. That walk said VALID for a rail the app never drew there.

The full suite is green: 1600.

## Open (written before the work)

- **Goal:** s55-t37's first live run loaded empty boards for two reasons: a drop piece on the level cell above a pillar, and a rail whose level end named the baseplate. The checker said VALID to both. Now:
  - a tile on a level cell that holds a pillar's top reads UNMEASURED;
  - a rail end whose retainer holds no tile at that cell is a rail to nothing, so it reads INVALID ("dead end") or, for a launch pad, "no marble loads".
- **Scope:** `traxgen/track_graph.py`, `tests/test_track_graph.py`.
- **Budget:** 25 minutes.
- **Done check:**
  1. *Step:* the two checks.
  2. *True after:* s55-t37's first-run course c1 (`screenshots/deliver/20261201-035316/c1.course`) no longer reads VALID; every earlier live record still reads as before; the full suite is green.
  3. *Miss cases:* a rail end on a cell whose tile sits on another layer reads VALID.
  4. *Reads:* the saved course file.
  5. *Check:* a test built from that course's structure (rebuilt with the bug, not the file, so the test runs anywhere), plus the suite.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What changed:**
  - `traxgen/track_graph.py`: the pillar-top check; `RailEnds` carries each end's surface; `_on_surface`; `_across` and the rail-end kind check resolve by surface.
  - `tests/test_track_graph.py`: 2 tests.
- **Evidence:**
  - `task_check`: in scope. `tests/test_track_graph.py`: 135 passed. Full suite: 1600 passed, 330 s.
  - The saved course `screenshots/deliver/20261201-035316/c1.course` reads UNMEASURED ("a DROP on the level cell above a pillar").
- **Decisions made inside the task:**
  - Pillar-top tiles are UNMEASURED, not INVALID. The app showed an empty board once; what it does with a piece there is not known.
  - A rail into a CATCH stays UNMEASURED.
- **For the record:** #43 is answered.
- **Friction:** two test expectations were wrong at first: check order, and what a correctly resolved rail meets. Fixed in the test, with the reasoning in its docstring.
- **Next:** the session close.
