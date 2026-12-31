# s61-t6 — the load cut's new pages join the close-only lists

**Status:** DONE

**In one paragraph:** Five pages take over state from `environment.md` and `plan.md` when the load cut lands. `task_check` now fails a task that changes one of them, and `close_check` reads each one back at the close. The list has one home, `STATE_PAGES` in `scripts/task_check.py`. The four pages of rules that moved out of `workflow.md` stay a task's to write.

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

- **What happened:** The tests were written first. On the unchanged scripts 10 of them failed (five paths in each file) and 54 passed. With `STATE_PAGES` added to `task_check.py`, spread into `CLOSE_ONLY`, and imported into `close_check.py`'s `ENTRIES_CANONICAL`, all 64 pass. The five names were taken from `git diff --stat 9b76433 s61-trial-5`, and from the four pages that say of themselves "only the session close writes this page", plus the page the plan's Phase 1 text moves to.
- **What changed:** `scripts/task_check.py` (`STATE_PAGES`, and `CLOSE_ONLY` spreads it), `scripts/close_check.py` (imports it into `ENTRIES_CANONICAL`), 11 new tests in `tests/test_task_check.py` and 6 in `tests/test_close_check.py`.
- **Evidence:** `uv run pytest tests/test_task_check.py tests/test_close_check.py -n 0 -q`: `10 failed, 54 passed` before the change, `64 passed` after. `uv run python -m scripts.affected_tests --base c1aba49 --run`: `64 passed`. `ruff check` on the four files: `All checks passed!`. `uv run python -m scripts.close_check` on the repo now lists the five pages, each `unchanged`, and ends `PASS close_check`. `s61-t6: in scope -- 4 files changed since open commit c1aba49, all declared`.
- **Decisions made inside the task:**
  - One list, in `task_check.py`, imported by `close_check.py`. Two copies would have needed a test to hold them together.
  - `task-routine.md`, `close-additions.md`, `drift-surfaces.md` and `panel.md` are left out on purpose. They hold rules moved from `workflow.md`, which a task may change once Colby has said yes to the words.
  - The whole suite was not run: the change is two tuples, and `affected_tests` ran every test file that imports either script.
- **For the record:**
  - `tools.md` (after the landing): `close_check` reads the five state pages back, and `task_check` fails a task that changes one.
  - A plan item, not done here: the kept-copies check (`sentence_check.py`, `kept_copies`) is still a trial script. Until it joins `close_check`, nothing at the close checks that the seven task-routine lines kept in `workflow.md` still match `task-routine.md`.
  - A plan item, with the container's leftovers: `.devcontainer/README.md` line 75 still says "the seven files only the session close may write" and names them.
  - Named, not fixed: `ruff format --check` would reformat one older call in `scripts/close_check.py` (`git_show`) and one in `tests/test_task_check.py` (`real_git`). Neither is this task's line.
- **Friction:** none.
- **Next:** the landing, as the close's first write.
