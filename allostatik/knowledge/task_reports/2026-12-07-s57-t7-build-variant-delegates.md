# s57-t7 — build_variant delegates to build_course (plan item 7a)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** `build_variant` in `scripts/sweep_starter_rotation.py` builds through `layout.build_course`, so the sweep's byte-identity guards catch generator drift.
- **Scope:** scripts/sweep_starter_rotation.py,tests/test_sweep_starter_rotation.py
- **Budget:** 1 hour, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `build_variant` is a call to `build_course`; every variant's bytes are unchanged (hashes before and after quoted); a generator-drift mutation fails more tests than before, as s24's panel measured (1 to 4).
  3. *Miss cases:* bytes change silently; the docstring that admits the guard cannot catch drift is left in place; the mutation count not measured.
  4. *Reads:* the script, its tests, `traxgen/layout.py`.
  5. *Check:* before/after sha256 of every variant equal, and the mutation's failing-test count before and after, quoted.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
