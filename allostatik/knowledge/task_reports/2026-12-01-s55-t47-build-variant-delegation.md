# s55-t47 — Plan item 7(a): `build_variant` delegates to `build_course`.

**Status:** DONE

**In one paragraph:** The sweep script's `build_variant` no longer copies the generator's layer and edits it; it hands the two tiles to `layout.build_course`, the builder the multi-plate work uses. Every variant's bytes are unchanged: 4,320 variants (every starter and goal rotation, the goal on all six sides, the starter at its default cell and at 19 cells around the origin) hash the same before and after, and that hash is now pinned in a test. The point is the control check. Before, a change to `generate_minimal()`'s layer went into both sides of the comparison, so the check passed it. Now the two sides are built by different code, and the same change fails three more tests than it did: 5 failing before, 8 after, the three new ones being the sweep scripts' control guards.

## Open (written before the work)

- **Goal:** Replace the sweep script's own course builder with `layout.build_course`, making its byte-identity guards real (s24 panel). Second wave of parallel tasks after Colby's "use it all"; own worktree, disjoint scope.
- **Scope:** scripts/sweep_starter_rotation.py, tests/test_sweep_starter_rotation.py.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* The bytes of every variant are unchanged; the guard catches a generator-drift mutation it missed before.
  3. *Miss cases:* a claim without its evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check` in the worktree before merge, plus the full suite after merge.
- **Outcomes declared before any live run:** none by the agent.

## Close

- **What happened:** `build_variant` now takes the starter's default cell from `base` (layer 0, still refusing a base without exactly one STARTER) and builds a one-plate course with `build_course`; the old hand-built cells and the `dataclasses.replace` copy are gone. Bytes were pinned first: a scratch script hashed all 4,320 variants with the old builder (`9b07f9f3...80ec`), the delegation reproduced that hash before the old code was deleted, and the hash became `EVERY_VARIANT_SHA256` in the test file. `_assert_control_matches_generator`'s docstring now says what it catches (generator drift and `build_course` drift, as well as a wrong variant rebuild) and what it still cannot (generator-vs-app drift).
- **What changed:** `scripts/sweep_starter_rotation.py` (+35/-53), `tests/test_sweep_starter_rotation.py` (+76/-1: the pinned-bytes test, a drift test for the control check, a same-cell refusal test).
- **Evidence:**
  - Mutation: `generate_minimal()`'s `layer_height` 0.0 -> 0.5, run with `PYTHONDONTWRITEBYTECODE=1` over the nine test files that use `generate_minimal` or `build_variant`, then restored. Before: 5 failed (test_graph's 2x2 sidecar rows, test_layout's byte identity, test_main's phase-1 bytes, two test_probe_half_hole arms), none in a sweep file. After: 8 failed, the same 5 plus `test_sweep_starter_rotation::test_control_variant_is_byte_identical_to_generator`, `test_sweep_goal_rotation::test_positive_control_variant_is_byte_identical_to_generator` and `test_sweep_goal_rotation::test_main_persists_verdict_and_abort_reason_into_the_sidecar` (the script's own runtime guard firing).
  - `uv run ruff check` on both files: All checks passed.
  - Full suite in the worktree: 1556 passed, 53 skipped, 1 deselected in 301.90s.
  - `task_check`: "s55-t47: in scope -- 3 files changed since open commit 2570908, all declared".
- **Decisions made inside the task:**
  - `base` stays in the signature: four scripts and three test files call `build_variant(base, ...)`, all with `generate_minimal()`, and changing them is outside this task's scope.
  - The variant reads the starter from layer 0 only, as before, so a multi-plate `base` behaves as it did.
  - The byte check is a pinned sha256 over a wide enumeration rather than a frozen copy of the old builder kept in the test file, which would be a second builder to maintain.
  - `ruff format --check` flags both files, but only on lines this task did not touch; left alone to keep the diff to the change.
- **For the record:**
  - `plan.md` item 7: (a) done (s55-t47). The panel's "1 failure to 4" is 5 to 8 on today's suite, because more tests now pin generator bytes (test_main, test_probe_half_hole, the 2x2 rows); the three sweep-side guards that now fire are the ones the panel meant. Line count is -18, not -39, because the control check's docstring grew to say what it catches.
  - `scripts/sweep_goal_rotation.py` and `scripts/probe_plate_membership.py` carry copies of the old docstring ("guards the variant builder only ... cannot detect generator-vs-app drift"). Still true about the app, but they now also catch generator drift; worth the same edit when those files are next in scope.
  - `tests/test_layout.py`'s module docstring says the two builders "do not share a code path"; `build_variant` now goes through one of them (`build_course`), which does not weaken that test but is worth knowing.
- **Friction:** The `TASK-OPEN` line says `base=3350a76`, while the brief said to branch from 2570908, the open commit; branched from 2570908 as told.
- **Next:** plan item 7(b), `STANDARD_SQUARE` out of `plates.py`.
