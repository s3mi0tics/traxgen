# s59-t18 — a board for rails into a CATCH's side, and `height_pieces.rail_cells`' endless loop

**Status:** DONE, with no board: the board's premise did not hold

**In one paragraph:** `height_pieces.rail_cells` now raises a clear `ValueError` for a rail whose far end is off its line, and returns the same cells as before for every straight rail. The CATCH-side board was not built. Read with each tile's own height, 409 app-saved rail ends meet a CATCH: 328 fall out of it, 76 are flat, 5 fall into it. All 5 are in tower courses; none is in a track of Colby's kinds, and the search builds none. A board would also need the planner to guess where a marble entering by side 2 leaves the CATCH, so it could not read VALID under a measured rule. `uv run python -m scripts.plan_unknowns --catch-rails` prints the counts, and the doc says why there is no board. No uploads; the s60 plan is unchanged.

## Open (written before the work)

- **Goal:** Add the second CATCH unknown s59-t16 found but did not board (a rail running into a CATCH's side 2 from a higher piece) to the next night's plan, and fix `scripts/height_pieces.rail_cells`, which loops forever on a rail whose ends are not in a straight line.
- **Scope:** `scripts/height_pieces.py`, `tests/test_height_pieces.py`, `scripts/plan_unknowns.py`, `tests/test_plan_unknowns.py`, `scripts/night_plans/s60-unknowns.json`, `allostatik/knowledge/docs/s60-unknowns.md`
- **Budget:** 90 minutes, no renders; at most 3 uploads; tests at `-n 1`.
- **Done check:**
  1. *Step:* make `rail_cells` refuse (raise) a rail whose ends are not in line, with a test; build the CATCH-side board and its control from Colby's set with the existing helpers, check it (UNMEASURED only on that one rule, `validate_strict` passes), upload, and add a probe round with a declared outcome to `s60-unknowns.json` and a paragraph to the doc.
  2. *True after:* `rail_cells` returns or raises on every input; the plan's dry run prints the new round; the board isolates its one rule.
  3. *Miss cases:* `rail_cells` changed for rails it handled before; the board's miss could be blamed on two unknowns; a round with no declared outcome.
  4. *Reads:* s59-t16's report and doc; `scripts/plan_unknowns.py`; `night --dry-run`.
  5. *Check:* the scope's tests pass at `-n 1`, and the report quotes the dry run.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - **The loop.** `rail_cells` walked from one end until it met the other. Now it takes exactly as many steps as the two ends are apart, then raises if it is not at the far end. On a straight line that is the same walk, so the cells are the same.
  - **The board's premise.** Before building, I read the corpus for the shape to copy. A one-off scratch read keyed heights by piece kind and world cell, my guess at how s59-t16's unkept read worked. It found 25 rails falling into a CATCH (towers modelled). Keyed by each tile's own layer it found 12. Read node by node on the saved courses, the committed command finds 5. All 5 are tower courses. Their far ends are a CANNON, a ZIPLINE_END and three CURVEs (scratch read), falls of 1 to 3. None starts at a STARTER, so the brief's example (a STARTER 94 up to a CATCH 79 up) did not hold up either.
  - **Why no board.** A CATCH lets a marble out only by side 2 (D125). A marble rolling in by side 2 has no measured way out, so the test could only read VALID if the planner picked an exit side. No saved course shows one. And the unknown holds back no search course and no track of Colby's kinds, the two pools the ranking sorts by.
- **What changed:**
  - `scripts/height_pieces.py`: `rail_cells` raises `ValueError` ("... is not a straight line in direction d") instead of looping.
  - `tests/test_height_pieces.py`: a hypothesis property (any straight rail covers exactly the cells it steps through), and 18 off-line rails (each direction, turned left, turned right, or behind) that must raise within 0.5 s.
  - `scripts/plan_unknowns.py`: `catch_rail_falls` and `--catch-rails`, which tally which way saved rails at a CATCH fall, split by towers and Colby's kinds.
  - `tests/test_plan_unknowns.py`: four tests of `catch_rail_falls`.
  - `allostatik/knowledge/docs/s60-unknowns.md`: a paragraph under "What gets no board" on rails falling into a catch.
- **Evidence:**
  - `task_check`: `s59-t18: in scope -- 5 files changed since open commit f73add1, all declared`.
  - `uv run pytest -n 1 -q tests/test_plan_unknowns.py tests/test_height_pieces.py`: 79 passed.
  - Every test file that imports what changed (`scripts.affected_tests --base HEAD`), at `-n 1`: test_height_pieces, test_plan_unknowns, test_probe_pillar_curve, test_probe_small_level, test_probe_spiral_height, test_render_finish, test_tower_census: 149 passed, 1 skipped; test_track_graph: 163 passed; test_trail: 71 passed, 15 skipped (saved runs live in the main checkout).
  - The ten boards' pinned sha256s still pass. `place` picks each board's spot from `rail_cells`, so any change in the cells would have moved a board.
  - Mutant: the old `while` loop put back. The off-line case `[0-far1]` failed with `TimeoutError` in 0.66 s; with the fix it passed in 0.09 s.
  - `ruff check` on the four Python files: all checks passed.
  - `uv run python -m scripts.plan_unknowns --catch-rails`: `rail ends at a CATCH: 409; falling out of it 328, flat 76, falling into it 5` / `of the 5 falling into it: in tracks of Colby's kinds 0, in courses with towers 5`.
  - `uv run python -m scripts.night --plan scripts/night_plans/s60-unknowns.json --until 06:30 --dry-run`: `4 round(s) fit by estimate before 2026-12-17 06:30 (4 in the plan, run once); up to 0 of 750 uploads`.
- **Decisions made inside the task:**
  - No CATCH-side board, no upload, no new round. The brief asked for one; the premise did not survive the read, and the board could not meet the brief's own check without the planner inventing an exit.
  - The tally is committed as a flag, not left in scratch, because it overturns a recorded note and the reviewer should be able to rerun it.
  - The tally reads saved courses as saved: `node_heights` already stacks towers. Tower courses are counted, not modelled, and split out.
  - The loop test guards with a 0.5 s timer and a fixed set of off-line rails, not hypothesis. A first version wrapped hypothesis examples in a 2 s alarm. Against the mutant it ran past 2 minutes and grew memory on a Mac with under 1 GB of swap free, so I stopped it.
  - `plan_unknowns.bernoulli` still adds its rail after `build`. `build` makes STRAIGHT rails only, so the workaround stays; it now gets an error, not a hang, if someone routes a turned rail through `Test.rails`.
- **For the record:**
  - s59-t16's "second CATCH unknown" does not hold. With each tile's own height, 5 of 409 app-saved rail ends at a CATCH fall into it, all in tower courses, none in a track of Colby's kinds. No board until towers have a model.
  - `height_pieces.rail_cells` raises on a rail whose ends are not in line; s59-t16's broken window is closed.
- **Friction:**
  - The first mutant run hung under hypothesis and had to be stopped (see Decisions).
  - Swap stood at 12.7 to 13.5 of 14.3 GB, so test files ran one group at a time.
- **Next:**
  - Nothing for the CATCH side until a tower model exists. If one is built, the 5 tower courses are JB2V5ZCWHH, NBGEJ3DYAO, OZV4R4XTPA, QVLLRI7SYC and YIRBW744JA.
