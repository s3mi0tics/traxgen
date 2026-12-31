# s61-t6 — the load cut's new pages join the close-only lists

**Status:** OPEN

**In one paragraph:** (written at the close)

## Open (written before the work)

- **Goal:** Before the load cut lands, make `task_check` fail a task that changes one of the five pages that take over state from `environment.md` and `plan.md`, and make `close_check` read those pages back at the close.
- **Scope:** `scripts/task_check.py`, `scripts/close_check.py`, `tests/test_task_check.py`, `tests/test_close_check.py`.
- **Budget:** one short sitting; no fresh sessions, no render.
- **Done check:**
  1. *Step:* the two lists grow by five paths.
  2. *True after:* `allostatik/knowledge/render.md`, `tools.md`, `other-surfaces.md`, `accounts.md` and `allostatik/knowledge/docs/plan-items-s61.md` are close-only for `task_check`, and `close_check` reports each one's changed sections in the entries shape.
  3. *Miss cases:* a path is spelled differently from the file the landing creates; a neighbour page that tasks may still write (`task-routine.md`, `close-additions.md`, `drift-surfaces.md`, `panel.md`) is caught too; the tests pass with the new paths taken out again.
  4. *Reads:* the two tuples, the file names on branch `s61-trial-5`, and the new tests run with the paths in and out.
  5. *Check:* the new tests fail on the unchanged scripts and pass on the changed ones; `uv run python -m scripts.affected_tests --base <open commit> --run` passes; `task_check s61-t6` reads in scope.
- **Outcomes declared before any live run:** none; there is no live run.

## Close

(written at the close)
