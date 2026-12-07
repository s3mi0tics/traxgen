# s57-t4 — teach the library the SkyTrax era (plan item 8)

**Status:** OPEN

**In one paragraph:** _written at close_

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

_written at close_
