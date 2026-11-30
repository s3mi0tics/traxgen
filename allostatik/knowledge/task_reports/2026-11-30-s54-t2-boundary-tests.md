# s54-t2 — the two arena test files t1 could not take

**Status:** DONE

**In one paragraph:** two arena tests from `s54-arena-opus` that t1's scope did not declare now run in the main suite. One tests `layout.world_placements`. The other fails if any module under `traxgen/` imports `scripts`, and a planted import in `traxgen/hex.py` showed it fails for real.

## Open (written before the work)

- **Goal:** land the arena base's tests for `layout.world_placements` and the package-boundary guard. Both were outside s54-t1's declared scope, so they get their own task rather than a widened t1.
- **Scope:** `tests/test_layout.py`, `tests/test_package_boundary.py` (new).
- **Budget:** 10 minutes.
- **Done check:**
  1. *Step:* apply `s54-arena-opus`'s diff to `tests/test_layout.py` and add its `tests/test_package_boundary.py`.
  2. *True after:* a test fails if any module under `traxgen/` imports `scripts`, and `world_placements` is tested for owning plates and for the ValueError.
  3. *Miss cases:* the boundary test passes vacuously because its regex never matches; the files land but don't run.
  4. *Reads:* `uv run pytest tests/test_layout.py tests/test_package_boundary.py`; a planted `import scripts` in a throwaway copy, run against the regex.
  5. *Check:* both files pass, and the planted import makes the boundary test fail.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** applied the Opus branch's `tests/test_layout.py` diff and its new `tests/test_package_boundary.py`, unchanged.
- **What changed:** `tests/test_layout.py`, `tests/test_package_boundary.py`.
- **Evidence:**
  - `s54-t2: in scope -- 2 files changed since open commit 472213f, all declared`.
  - Both files pass, 30 tests. Ruff is clean.
  - Planting `import scripts.chime` in `traxgen/hex.py` gave `1 failed, 1 passed`. After restoring it, both pass and `git diff traxgen/hex.py` is empty.
- **Decisions made inside the task:** none.
- **For the record:** nothing beyond t1's items.
- **Friction:** none.
- **Next:** s54-t3, interrogate.
