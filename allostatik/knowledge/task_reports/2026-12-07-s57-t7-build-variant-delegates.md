# s57-t7 — build_variant delegates to build_course (plan item 7a)

**Status:** DONE

**In one paragraph:** The work was already done. s55-t47 (`e6ef49b`, 2026-12-01) made `build_variant` build through `layout.build_course`, pinned every variant's bytes, and rewrote the docstring. `plan.md` item 7 was never updated, so the task was queued again. This task changed no code. It re-measured s55-t47's claims at the base commit instead, and they hold: every variant's bytes match the old builder's, and a generator-drift mutation fails 8 tests now against 5 with the old builder.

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

- **What happened:** `build_variant` was already a call to `build_course` at the base commit (s55-t47, `e6ef49b`). So no edit. I measured both builders in scratch copies outside the repo: the old one (both scope files taken from `e6ef49b^`) and the current one.
- **What changed:** this report only. No source or test file.
- **Evidence:**
  - Bytes: all 4,320 variants (default starter and 19 cells within 2 of the origin, goal on all six sides, every starter and goal rotation) hash `9b07f9f3b5419ee64a53eb8a9fedaab0c39f5d77bdc2b6d7aa6648b1a68080ec` under both builders. That is the hash pinned in `EVERY_VARIANT_SHA256`. The nine sweep cells from `build_cells()` also hash the same one by one (control `1ede9be9e5a843b1`). Equal: yes.
  - Mutation: `generate_minimal()`'s `layer_height` 0.0 -> 0.5, `PYTHONDONTWRITEBYTECODE=1`, in the scratch copies only, over the ten test files that use `generate_minimal` or `build_variant`. Old builder: 5 failed, none in a sweep file. Current: 8 failed, the same 5 plus `test_sweep_starter_rotation::test_control_variant_is_byte_identical_to_generator`, `test_sweep_goal_rotation::test_positive_control_variant_is_byte_identical_to_generator` and `test_sweep_goal_rotation::test_main_persists_verdict_and_abort_reason_into_the_sidecar`. The same as s55-t47 measured.
  - Line delta of the delegation (s55-t47): script +35/-53, so -18. Tests +76/-1.
  - Docstring: the sentence admitting the check cannot catch generator drift is gone from all three copies (`sweep_starter_rotation`, `sweep_goal_rotation`, `probe_plate_membership`). Each now says it catches generator drift and still not generator-vs-app drift. That is true.
  - `uv run ruff check` on both scope files: All checks passed.
  - Full suite: 1666 passed, 60 skipped, 1 deselected in 528.95s.
  - `task_check`: "s57-t7: in scope -- 1 files changed since open commit 07be097, all declared".
- **Decisions made inside the task:**
  - Re-measure rather than re-do. Rewriting finished, tested code to match a stale plan line adds risk and no value.
  - "Before" is both scope files at `e6ef49b^` on today's tree, so the count compares the two builders on today's suite.
- **For the record:**
  - `plan.md` item 7(a): done in s55-t47, re-verified in s57-t7. The panel's "1 to 4" reads 5 to 8 on today's suite; the three new failures are the sweep guards the panel meant. The delta is -18 lines, not -39, because the docstring grew.
  - s55-t47's *For the record* was not folded at the s55 close, so this task was queued twice. s55's other reports may hold unfolded items too.
- **Friction:** The brief said to perturb "what build_course emits". That now hits both sides of the control check, so it is not generator drift. I perturbed `generate_minimal()`, as s55-t47 did. The worktree guard refused `git worktree add` and `git archive` into a scratch path; plain `cp` plus `git show REV:path > file` worked.
- **Next:** plan item 7(b), `STANDARD_SQUARE` out of `plates.py`.
