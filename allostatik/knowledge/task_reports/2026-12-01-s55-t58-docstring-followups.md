# s55-t58 — s55-t47's out-of-scope notes: two scripts' docstrings and test_layout's still describe the control check as it was before build_variant delegated.

**Status:** DONE

**In one paragraph:** The three texts s55-t47 named now say what the control checks catch since `build_variant` delegates to `layout.build_course`. The two sweep-side control docstrings (`sweep_goal_rotation._assert_control_matches_generator`, `probe_plate_membership._assert_certified_control_matches_generator`) say the check now catches generator drift and `build_course` drift as well as a wrong variant rebuild, and still cannot catch generator-vs-app drift. `tests/test_layout.py`'s module docstring keeps "do not share a code path", which is still true of the two builders it compares, and adds that `build_variant` now goes through `build_course`. Docstrings only; no code changed.

## Open (written before the work)

- **Goal:** Update those three docstrings to what the check now catches. Third wave of parallel work after Colby's "use it all".
- **Scope:** scripts/sweep_goal_rotation.py, scripts/probe_plate_membership.py, tests/test_layout.py.
- **Budget:** 15 minutes.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* The three docstrings match s55-t47's behaviour; no code change.
  3. *Miss cases:* a claim without evidence; a file outside scope touched.
  4. *Reads:* named in the close.
  5. *Check:* `task_check`, and the full suite after merge.
- **Outcomes declared before any live run:** none.

## Close

- **What happened:** Three docstring edits, worded after `sweep_starter_rotation._assert_control_matches_generator`'s s55-t47 docstring. `sweep_goal_rotation`'s was a one-liner with no claim about coverage; it now carries the same paragraph and points at the starter-rotation original.
- **What changed:** `scripts/sweep_goal_rotation.py` (+12/-1), `scripts/probe_plate_membership.py` (+10/-5), `tests/test_layout.py` (+3/-1); all inside docstrings.
- **Evidence:**
  - `uv run ruff check` on the three files: All checks passed.
  - `uv run pytest -q tests/test_layout.py tests/test_sweep_goal_rotation.py`: 71 passed.
  - `task_check`: in scope (line in the hand-back).
- **Decisions made inside the task:**
  - `test_layout.py` keeps "do not share a code path": it is about `generate_minimal()` versus `build_course()`, and that is still true. The added sentence says `build_variant` is on the `build_course` side.
  - `sweep_goal_rotation`'s `RuntimeError` message still says "this script's variant builder differs from the generator". It is a code string, not a docstring, so the brief kept it out; it is now incomplete (the generator or `build_course` could be the side that moved), and `sweep_starter_rotation`'s message already says "the generator and layout.build_course disagree".
- **For the record:**
  - s55-t47's three docstring follow-ups are done (s55-t58).
  - `scripts/sweep_goal_rotation.py`'s control-failure message (line ~197) is worth `sweep_starter_rotation`'s wording when that file is next in scope for code.
- **Friction:** none.
- **Next:** none from this task.
