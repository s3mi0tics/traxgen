# s57-t4 — teach the library the SkyTrax era (plan item 8)

**Status:** STOPPED — needs Colby: the new enum members let 60 more v5 corpus courses parse, and one of them (`PIY8D8HQN4`) breaks three corpus-pinned tests outside this task's scope. May a new task update those tests' expected sets (`tests/test_validator.py`, `tests/test_probe_corpus_rails.py`), or should the corpus readers be held to the old 640 courses?

**In one paragraph:** The library now reads SkyTrax (v7) courses. It has the new enum members, copied from upstream, and a separate v7 parser that checks the file's sha256 tail. All 31 v7 courses in the corpus parse, and all 31 match murmelbahn's own dump exactly. A side effect: 60 v5 courses that used the new piece numbers used to fail to parse, and now parse. One of them has rails the validator flags, so three tests that pin corpus-wide results fail. Those tests are outside this task's scope, so the task stops there.

## Open (written before the work)

- **Goal:** Parse v6-v7 (SkyTrax) course files per murmelbahn upstream `8d7974a`: `CourseSaveDataVersion` 6-7, `CourseElementGeneration` 10-13, `TileKind` 94-126, and the skytrax body, with the source commit noted per `.cursorrules`.
- **Scope:** traxgen/types.py,traxgen/parser.py,traxgen/domain.py,traxgen/_dump_format.py,tests/test_parser.py,tests/test_skytrax.py,tests/fixtures/skytrax/
- **Budget:** 4 hours, no renders, no uploads.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* the parser reads every v7 course in `~/Claude/Projects/traxgen-corpus/raw/` without error, or names each one it refuses and why; enum members are copied from upstream exactly (numbers and spellings); existing v4 parsing and round-trips unchanged.
  3. *Miss cases:* an enum renumbered or respelled; a v7 file 'parsed' by skipping bytes it does not understand; existing parser tests weakened; a fixture committed that came from the corpus without the corpus policy's say-so.
  4. *Reads:* murmelbahn source at `8d7974a` (`lib/src/app/skytrax.rs` and its enums), the corpus `raw/*.course`, the existing parser tests.
  5. *Check:* a count over the corpus of v7 files parsed / refused, quoted in the report, and the full suite passing.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
  - Upstream commit `8d7974a` is not in murmelbahn's history any more (rewritten). I used main at `e5a3d692e132` (2026-12-06). The SkyTrax code first appears there in `08699e6989a8`.
  - `types.py`: `CourseSaveDataVersion` 6 and 7, `CourseElementGeneration` 10-13, `TileKind` 94-126, and `RailKind` 17-22. The task did not name the rails, but v7 courses use them (103 of 324 v7 rails in the corpus), so the parser needs them. Names are upstream's CamelCase split into SCREAMING_SNAKE, so the dump renders upstream's exact names. Old members unchanged.
  - `domain.py`: `SkyTraxLayer`, `Connector`, `SkyTraxCourse`, with upstream's field names. Cells, rails, pillars and walls reuse the v4 types.
  - `parser.py`: `parse_skytrax_course`, `parse_any_course`, and `UnsupportedVersionError` (a `ValueError`). `parse_course` now refuses v6 and v7 by name. Before, it refused them only because the enum did not know 6 or 7; with the enum taught, it would have misread a v7 body through the v4 layout.
  - The 32-byte tail is the sha256 of every byte before it. Measured on the corpus; upstream leaves it unread. The parser checks it and refuses a mismatch.
  - `_dump_format.py`: `skytrax_course_to_dump_dict`, upstream's serde shape.
  - Corpus: v7 parsed 31, refused 0. Every one matches murmelbahn's `/dump` exactly (31 of 31, fetched 2026-12-07, read-only GETs). Across all 808 files: v3 332, v4 191, v5 177, v7 31 parse; v2 77 refused (`ZIPLINE_ADDED_2019`, garbage `TileKind` values from a different layout; unchanged from before). At base `07be097`: v5 117 parsed, 60 refused (`94 is not a valid TileKind` and similar), v7 31 refused.
  - The 60 newly parsed v5 courses carry generations `AUTUMN_2024`, `SPRING_2025`, `ADVENT_2025` and slope pieces (`K_*`, `ELECTRIC_CANNON`).
- **What changed:** `traxgen/types.py`, `traxgen/domain.py`, `traxgen/parser.py`, `traxgen/_dump_format.py`, `tests/test_skytrax.py` (new, 24 tests with test_parser), `tests/fixtures/skytrax/{4YCV8JHLX7,X3WEQ6F296}.dump.txt` (murmelbahn's dumps of the two already-committed oracle courses). No corpus file committed (D043). `tests/test_parser.py` untouched.
- **Evidence:**
  - `s57-t4: in scope -- 11 files changed since open commit 2a74d19, all declared`
  - `uv run pytest tests/test_skytrax.py tests/test_parser.py`: 24 passed.
  - Full suite: `3 failed, 1685 passed, 60 skipped, 1 deselected in 535.93s`. The three:
    - `tests/test_probe_corpus_rails.py::test_corpus_level_plus_one_clears_the_six_one_past_rails_and_flags_nothing_new` (extra code `PIY8D8HQN4`)
    - `tests/test_probe_corpus_rails.py::test_corpus_the_last_five_are_the_only_rails_past_and_far_past` (9 extra rails, first `('PIY8D8HQN4', 53)`)
    - `tests/test_validator.py::test_the_corpus_rails_one_past_onto_a_level_are_within_the_limit` (extra `PIY8D8HQN4` rails 53, 73, 97, 123, 146, ...)
  - Cause, checked: `PIY8D8HQN4` is v5 (`LIGHT_STONES_2023`), generation `ADVENT_2025`. At base it refused with `94 is not a valid TileKind`; now it parses. Its flagged rails are `STRAIGHT`.
  - `ruff check` on the five changed files: all checks passed.
- **Decisions made inside the task:**
  - Keep `parse_course` returning `Course` only, and add `parse_skytrax_course` / `parse_any_course`. About 40 files call `parse_course` and read `.layer_construction_data`; a v7 object would have broken the ones that loop over the corpus.
  - Use upstream main `e5a3d692e132`, since `8d7974a` no longer exists.
  - Add `RailKind` 17-22, because v7 rails need them.
  - Check the sha256 tail and refuse a mismatch, the same strictness as the v4 "bytes left over" check.
  - Commit dumps of the two existing oracle courses, not any corpus course.
  - Stop rather than edit the three out-of-scope tests.
- **For the record:**
  - plan.md item 8: done for types and parser at upstream `e5a3d692e132`; `8d7974a` is gone from upstream history. `mine_ports.py` and the probe scripts were not part of this task.
  - plan.md open question #13: the v7 tail is the sha256 of all preceding bytes (31 of 31 corpus files).
  - plan.md / D043 note: the corpus readers now see 700 parsed pre-SkyTrax courses, not 640 (60 v5 courses use SkyTrax-era piece numbers). Every corpus-wide count pinned at 640 may move.
  - The triggered review "When murmelbahn's schema changes upstream" can retire.
- **Friction:** The task scope did not include the corpus-pinned tests that any enum addition moves. A future schema task should declare `tests/test_validator.py` and `tests/test_probe_corpus_rails.py`, or the session should decide in advance whether corpus results may move.
- **Next:** Colby's call on the question above. If yes, a task with scope `tests/test_validator.py,tests/test_probe_corpus_rails.py` (and possibly `scripts/probe_corpus_rails.py`) looks at `PIY8D8HQN4`'s flagged rails and updates the pinned sets.
