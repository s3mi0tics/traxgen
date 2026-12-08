# s58-t39 — affected_tests: the tests that touch what a change changed

**Status:** DONE

**In one paragraph:** `scripts/affected_tests.py` lists every test file a change can break by following imports backwards, function-level imports included, and `--run` runs them.

## Open (written before the work)
- **Goal:** A script that lists every test file importing, directly or through other modules, the files a branch changed, so an agent that may not run the whole suite still runs every test its change can break (s58-t37: two breaks got through because agents ran only their own tests).
- **Scope:** `scripts/affected_tests.py`, `tests/test_affected_tests.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* from `git diff --name-only BASE`, follow imports backwards through `traxgen/`, `scripts/` and `tests/` (stdlib `ast`), and print the test files to run, or `pytest` arguments with `--run`.
  2. *True after:* for s58-t26's change (`scripts/piece_timing.py`), it lists `tests/test_probe_race.py` and `tests/test_race_result.py` beside `tests/test_piece_timing.py`.
  3. *Miss cases:* an import inside a function missed; `from scripts import x` read as importing `scripts` only; a changed test file not listed itself.
  4. *Reads:* the repo's Python files.
  5. *Check:* the test pins the s58-t26 case on the real repo and covers a function-level import, and the script runs in under 10 seconds.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I wrote the script and its test. The script reads every Python file in `traxgen/`, `scripts/` and `tests/` with `ast`, builds a map of who imports whom, and walks it backwards from the changed files. It found the s58-t26 case on the real repo.
- **What changed:** `scripts/affected_tests.py` and `tests/test_affected_tests.py`.
- **Evidence:** 4 tests pass serially. Ruff is clean on both files. On the real repo, a change to `scripts/piece_timing.py` lists `test_piece_timing`, `test_probe_race` and `test_race_result`, in well under 10 seconds. Run on this task's own change, it lists `tests/test_affected_tests.py`, which is right. task_check: `s58-t39: in scope -- 3 files changed since open commit c9c9e7a, all declared`.
- **Decisions made inside the task:** An import inside a function counts. `from scripts import x` counts as importing `scripts.x`. Importing `a.b.c` also counts as importing `a` and `a.b`. A change to `conftest.py`, `pyproject.toml`, `uv.lock` or `tests/fixtures/` lists every test, because no import shows that link. The default base is `main`, using the merge-base when git can find it.
- **For the record:** `uv run python -m scripts.affected_tests [--base REF] [--run]` is the lever: run it before saying a change is done. It does not see a module run by name in a subprocess or loaded by string, such as `python -m scripts.x`.
- **Friction:** None.
- **Next:** Put the command in the worker kickoff so every agent runs `--run` before it closes.
