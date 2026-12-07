# s57-t10 — stale pointers and names that s57-t8 found in code and docs

**Status:** DONE

**In one paragraph:** All four items are fixed. `read_ring_board` no longer reads a frame folder that never played. By default it takes the first folder whose stop square showed, top level first, then `run_1`, `run_2` and so on, and it refuses with a clear message when none did. For `5H5NQ7HT7D` it now picks `run_1`, and `read_ring_board CURVE` agrees with the curve rule on all six rotations. The layer-kinds doc line now has a corpus table re-derived today: 700 pre-SkyTrax and 31 v7 courses. `probe_plate_arrangement.py` names plan item 8 and says v7 parses since s57-t4. In `height_pieces.py`, `LEVEL_SMALL` is now `LEVEL_LAYER_SMALL`, with a new `LEVEL_TILE_SMALL` (7). The `*_rail` / `*_fall1` / `*_fall2` names stay, because data on disk is keyed on them; a comment and a test now say what they mean.

## Open (written before the work)

- **Goal:** Fix the code- and doc-side items s57-t8 listed as dropped: `read_ring_board`'s default frame folder for `5H5NQ7HT7D` (s55-t49), the stale line in `docs/refs/layer-kinds-and-world-coords.md` (s52-t7), `probe_plate_arrangement.py`'s "item 5" for v7 (s52-t7), and `height_pieces.py`'s `LEVEL_SMALL` and `*_rail` / `*_fall1` / `*_fall2` names (s55-t61).
- **Scope:** scripts/read_ring_board.py,tests/test_read_ring_board.py,docs/refs/layer-kinds-and-world-coords.md,scripts/probe_plate_arrangement.py,scripts/height_pieces.py,tests/test_height_pieces.py
- **Budget:** 90 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* each of the four items is fixed or, where a rename would break a manifest already on disk, the report says so and leaves a comment instead; tests pass.
  3. *Miss cases:* a rename that breaks reading a manifest on disk (`screenshots/height_pieces/cases.json` keys); `read_ring_board` changed so it still silently reads a tutorial frame for some other code; a doc line rewritten with a figure not re-derived.
  4. *Reads:* s57-t8's report rows 10 and 13 and its s55-t61 PARTLY row; the four files; `screenshots/height_pieces/cases.json`.
  5. *Check:* the full suite's summary line with zero failures beyond the three s57-t9 owns, and the report's per-item line.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  1. *`read_ring_board`'s default frames (s55-t49).* New `run_frames(code_dir)`. It looks at the code's folder, then its `run_<n>` folders in number order. It returns the first whose `frames.json` shows the stop square at least once. If none does, it raises `NoRunFramesError`, and the command prints `refused: ...` and exits 2. `read` uses it for both defaults; `--with-goals` / `--without-goals` still override. Checked on every ring-board manifest on disk. `5H5NQ7HT7D` (CURVE, goal-less) now reads `run_1`, and so does `YFUGDSMDUH` (CROSS, goal-less), whose top level was also not a run. `read_ring_board CURVE` gives residual 0.30 px and agrees on all six rotations. `8NN7VNHLIA` (CROSS, with goals) is refused: s47-t4 says that board only ever loaded onto the build tutorial. Before, it would have been read silently. Every other board keeps its top-level folder.
  2. *`docs/refs/layer-kinds-and-world-coords.md:42` (s52-t7).* I replaced "No other fixtures probed yet" with a table. I re-derived it today over the 808 corpus files with `parse_any_course` at `7f6a2e5`: 700 v3-v5 parse, 31 v7 parse, 77 v2 are refused. v3-v5: BASE_LAYER_PIECE 5,053 layers in 700 courses, LARGE_LAYER 1,639 in 417, SMALL_LAYER 752 in 201. v7: 283 in 31, 7 in 3, 12 in 4. BASE_LAYER and LARGE_GHOST_LAYER: 0 everywhere. It also cites s52-t7's 640-course figures and its descriptions of the three kinds that occur. The script was in the scratchpad (`layer_kinds.py`) and was not committed.
  3. *`probe_plate_arrangement.py:46` (s52-t7).* The comment now names plan item 8 and says v7 parses since s57-t4 (`parse_skytrax_course`). It also says why the probe still skips v7: its tallies stay comparable with the figures `plates.py` and `graph.py` cite. `UNSUPPORTED_VERSIONS` is unchanged.
  4. *`height_pieces.py:57` (s55-t61).* `LEVEL_SMALL` became `LEVEL_LAYER_SMALL` (6, the layer's height). A new `LEVEL_TILE_SMALL = LEVEL_LAYER_SMALL + LEVEL_RAISE` (7) says where tiles stand. The values did not change, so the built courses' bytes did not either. The case names are **kept**. They key `screenshots/height_pieces/cases.json` rows and its `.course` files, `tests/test_track_graph.py`'s `HEIGHT_LIVE` (outside scope) and the labelled level runs `tests/test_trail.py` reads. A comment in `drop_into_catch` now says `*_rail` rises 1, `*_rail_fall1` is flat and `*_rail_fall2` falls 1. A new test pins that from the built courses' tile heights.
- **What changed:** `scripts/read_ring_board.py`, `tests/test_read_ring_board.py` (4 new tests), `docs/refs/layer-kinds-and-world-coords.md`, `scripts/probe_plate_arrangement.py`, `scripts/height_pieces.py`, `tests/test_height_pieces.py` (3 new parametrized cases), and this report.
- **Evidence:**
  - Full suite: `3 failed, 1765 passed, 1 deselected in 567.45s (0:09:27)`. The 3 failures are the corpus-rail tests s57-t9 owns: `test_probe_corpus_rails.py::test_corpus_level_plus_one_clears_the_six_one_past_rails_and_flags_nothing_new`, `test_probe_corpus_rails.py::test_corpus_the_last_five_are_the_only_rails_past_and_far_past` and `test_validator.py::test_the_corpus_rails_one_past_onto_a_level_are_within_the_limit`.
  - Ruff on the six files: `All checks passed!`
  - `task_check`: `s57-t10: in scope -- 7 files changed since open commit 7f6a2e5, all declared`.
  - The ledger's `TASK-CLOSED` line is left to the orchestrator: this task's brief forbids editing the ledger.
- **Decisions made inside the task:**
  - A folder counts as a run when its stop square showed at least once. That is the probe's own sign that play ran.
  - When several folders played, the default takes the first (top level, then the lowest `run_<n>`), so a board whose top level played reads as before.
  - The exception is named `NoRunFramesError`, because ruff's N818 wants the suffix.
  - The probe keeps skipping v7. Reading it would change figures cited elsewhere, so that needs a re-derivation task of its own.
  - The height-piece case names are kept and explained, not renamed, because data on disk is keyed on them.
- **For the record:**
  - `plan.md` Deferred cleanup / item 18: `read_ring_board` no longer reads a frame folder that never played. It takes the first run whose stop square showed, or refuses. `8NN7VNHLIA` (CROSS goal board) has no run on disk, so `read_ring_board CROSS` needs that board played first (s57-t10).
  - `plan.md` #10: on the corpus as s57-t4's parser reads it (700 v3-v5 + 31 v7), BASE_LAYER and LARGE_GHOST_LAYER still occur in no course; the v2 files are refused, so they are where to look next (s57-t10, `docs/refs/layer-kinds-and-world-coords.md`).
  - s57-t8 rows 10 and 13 and the `height_pieces` half of the s55-t61 PARTLY row are discharged. Still open from that row: `scripts/probe_corpus_rails.py:327`'s comment calling 6 route_search's `DROP_GAP`. It was outside this task's scope.
- **Friction:** this agent's shell refused multi-step and heredoc commands as "too complex to verify", so files were written with the edit tools and commands were split up. No effect on the work.
- **Next:** if Colby wants CROSS read by `read_ring_board`, play `8NN7VNHLIA` with `probe_finish_frames --link`. Also: the `probe_corpus_rails.py:327` comment.
