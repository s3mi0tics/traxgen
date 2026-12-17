# s59-t19 — night.json stores each round's folder so it survives the worktree that ran it

**Status:** DONE

**In one paragraph:** `night.json` now stores every path relative to the night folder, so a night copied to another checkout with its `screenshots/` still finds its rounds. Old s58 files still read. Their absolute paths pass through the same reader unchanged, and `night_report`'s fallback still finds a folder whose worktree is gone. On both s58 nights, `night_report` prints exactly what it printed before.

## Open (written before the work)

- **Goal:** `night.json` stores each round's folder as an absolute path inside the checkout that ran it, so it goes stale once that worktree is removed (s58-t25, plan.md *Named, not fixed*); store it relative to the night folder, and read old absolute paths as before.
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 60 minutes, no renders; tests at `-n 1`.
- **Done check:**
  1. *Step:* write round folders relative to the night folder; resolve them on read; fall back for an absolute path, and for a gone folder as `night_report` already does.
  2. *True after:* a night moved to another checkout still finds its rounds; an s58 `night.json` still reads.
  3. *Miss cases:* an old night.json fails to read; a resumed night writes a mix it cannot read back.
  4. *Reads:* s58-t25's report; `screenshots/night/` in the main checkout (read-only).
  5. *Check:* the scope's tests pass at `-n 1`, and `night_report` on the s58 night's folder prints as before.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I added two small functions to `night.py`. `record_path` writes a path relative to the night folder. `resolve_path` reads it back as an absolute path. An old absolute path goes through `resolve_path` unchanged, because joining a folder with an absolute path keeps the absolute path. The runner now records with the first function and reads with the second. `night_report` reads through `resolve_path` first, then falls back as before.
- **What changed:**
  - `scripts/night.py`: `record_path` and `resolve_path`. A deliver round's folder (in `running` and in the round) is recorded relative. A probe round's `results`, `judge_output` and `frames` are too. deliver still gets an absolute `--out`, because it runs from the repo root. The module docstring says all this.
  - `scripts/night_report.py`: `resolve_folder` reads through `resolve_path`. Before, it tried the recorded string against the current directory.
  - `tests/test_night.py`: two existing tests now expect relative paths. Two new tests: a night moved to another checkout resumes and reads the round it died in, and an s58-shaped `night.json` with absolute folders resumes into a mixed file that still reads back.
  - `tests/test_night_report.py`: one new test, a relative folder that only its recorded path can find.
- **Evidence:**
  - Tests: `scripts.affected_tests --base 5ee905e` named six files. At `-n 1`: 216 passed, 1 skipped (`test_deliver.py:325`, no s55-t37 level run on this machine; not this change). The junit file shows 0 failures and 0 errors. The two in-scope files alone: 131 passed.
  - The new tests fail on the old code, for the predicted reason. Moved night: round 2 reads `'interrupted' != 'played'`. s58 resume: the new round's folder comes out absolute. Report: `coverage: 3 of 3 placements missing`, because the folder is never found.
  - `ruff check` on the four files: clean.
  - `task_check`: `s59-t19: in scope -- 4 files changed since open commit 5ee905e, all declared`.
  - Real data: `night_report --no-coverage` on `screenshots/night/20261207-231939` and `20261208-000830` (main checkout) prints the same text before and after. Both nights' worktrees are gone, so this run went through the fallback. The first night: 12 codes, 54 placements held. Block B: 17 codes, 46 placements held, 63 uploads, 7 boots (2 dead).
  - Real data, new format: I copied block B's `night.json` and deliver manifests to a scratch checkout. The folders were written as `../../deliver-elsewhere/<stamp>`, where the fallback cannot look. The report matched the in-place one line for line, except tokens: the meter found no transcripts under the scratch path, as expected.
- **Decisions made inside the task:**
  - Every path in `night.json` is relative, not only the deliver folder. One rule for the whole file is easier to read than a mix. A probe round's files go stale the same way.
  - A path loaded from an old file is kept as written, not rewritten. Rewriting a path into a removed worktree as relative would still point nowhere, and it would change the record. So a resumed s58 night writes a mix, and `resolve_path` reads each entry on its own.
  - `resolve_path` returns an absolute path. deliver runs with the repo root as its working directory, and `--resume` may be given a relative folder.
  - `night_report` keeps its same-name fallback. s58's two nights need it.
- **For the record:** `night.json` stores every path relative to the night folder from s59-t19 (`night.record_path` and `night.resolve_path`). This closes plan.md's *Named, not fixed* line from s58-t25. s58 nights still read through `night_report`'s fallback.
- **Friction:** None. The worktree built its own `.venv` on the first `uv run --directory`, as the environment notes say it will.
- **Next:** Main session reviews and merges `s59-t19`. On the next night, check that `night.json` holds `../../deliver/<stamp>` folders.
