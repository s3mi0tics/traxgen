# s59-t73 — the turned-boards probe's --upload leaves a finished manifest alone, and its judge says who decides

**Status:** DONE

**In one paragraph:** `scripts/probe_step_turned.py --upload` now writes only after an upload. A second run with a code stored for every course leaves `manifest.json` and each `.course` file untouched (measured). A course that builds other bytes than its stored upload keeps its stored code and file, is not uploaded again, and is named on the report's `board:` line with exit code 2 (measured). The judge's line for outcome (d) no longer says a third play decides. It says the judge takes no majority and Colby decides from the frames. What the probe builds and what the judges read are unchanged (measured by diffing their output). The saved manifest under `screenshots/` was not touched.

## Open (written before the work)

- **Goal:** scripts/probe_step_turned.py --upload saves again after publish, so it rewrites manifest.json and every .course file even when it uploads nothing; a board that now builds other bytes, or reads wrong, loses its stored share code and its uploaded file (audit of 2026-12-22, row 1). And the judge's line for differing runs says a third play decides, while turned_outcome returns (d) for any differing results and takes no majority (row 7). Fix both without changing what the probe builds, uploads or judges.
- **Scope:** `scripts/probe_step_turned.py`, `tests/test_probe_step_turned.py`
- **Budget:** 60 minutes; no emulator, no uploads, no network; one niced process at a time
- **Done check:**
  1. *Step:* change scripts/probe_step_turned.py and its tests only: --upload writes nothing when it uploads nothing, never drops a stored code or its uploaded .course file, and says so plainly when a board's bytes no longer match its stored upload; HEADS for outcome (d) says who decides and promises no third play; the names scripts/probe_step_sides.py imports from this module keep their meaning (crowded, read_one, runs_of, Reading, RESULTS, REFUSED, FINISHED, MISSED, FRAMES_ROOT)
  2. *True after:* with a manifest that holds a code for every row and an uploader that raises if called, main(['--upload']) leaves manifest.json and every .course file byte for byte as they were; a row whose board now builds other bytes keeps its stored code and file and is named on stdout; turned_outcome([FINISHED, MISSED, FINISHED]) is still (d); --judge over the saved runs prints the same verdict lines as before the change except the reworded (d) heading; tests/test_probe_step_sides.py still passes
  3. *Miss cases:* the manifest rewritten with equal content (same bytes by luck of key order, but written); a stored code dropped when the board changed; a first upload that no longer saves its code; the plan JSON's declared sentence or the report's declared sentence edited (a test pins them word for word); a name probe_step_sides imports renamed
  4. *Reads:* scripts/probe_step_turned.py lines around the --upload branch and publish; turned_outcome and HEADS; tests/test_probe_step_turned.py; scripts/probe_step_sides.py's import line; screenshots/step_turned/manifest.json as it stands (read-only)
  5. *Check:* the new tests pass with -n 0; uv run python -m scripts.affected_tests --run passes; a diff of --judge's output before and after shows only the (d) heading's words; screenshots/step_turned/manifest.json has the same sha256 before and after the work; task_check says in scope
- **Outcomes declared before any live run:** none, because there is no live run

## Close

- **What happened:**
  - Read the probe, its tests and `scripts/probe_step_sides.py`'s import of it. Saved the output of both judges and of the dry run before any edit.
  - Wrote three tests first and ran them against the probe as it stood. All three failed for the reason named in the goal (commit `cb826f4`). Then made the fix (commit `e84139c`).
  - Cause of the rewrite: `main` called `save` once more after `publish`, which already saves after each upload.
  - Cause of the lost code: `main` handed `publish` a table from sha256 to code. A course that built other bytes found no code there, so `publish` uploaded it again and `save` wrote the new row and file over the stored ones.
  - The fix: `publish` takes the stored manifest's rows. What it hands `save` starts from those rows. A stored row that has a code is replaced only by a row of the same bytes. A course whose stored upload is of other bytes gets one more line in its `wrong` list, so the checks that were already there keep it from being uploaded, print it, and give exit code 2. `main` no longer saves after `publish`.
  - Outcome (d): `HEADS["d"]` now reads "the runs differ: the judge takes no majority; Colby decides from the frames". `turned_outcome` is unchanged.
  - Time: about 25 of the 60 minutes (open commit 08:00, fix commit 08:18, then this report).
- **What changed:** `scripts/probe_step_turned.py` (`publish`, `main`'s `--upload` branch, `HEADS["d"]` and the comment above it) and `tests/test_probe_step_turned.py` (three new tests, one fixture, two helpers, and the existing calls of `publish` moved to its new first argument). Commits `cb826f4` (the failing tests), `e84139c` (the fix), and the commit that adds this close.
- **Evidence:** every line here is measured unless it says otherwise.
  - `task_check`: `s59-t73: in scope -- 7 files changed since open commit 83a6cdb, all declared`. The 7 are the 2 files in scope, this report, the ledger, and the open halves of s59-t74 to t76, which sit on this branch's base.
  - `tests/test_probe_step_turned.py` with `-n 0`: 46 passed before the work. With the three new tests and no fix: 3 failed, 46 passed. With the fix: 49 passed.
  - The three failures before the fix, by their assertion:
    - nothing-to-upload run: each of the 4 files had the same sha256 and a new write time, where the test had set the time to 2001.
    - other-bytes board: `assert (4 == 3)` on the count of uploads. The board was uploaded a second time.
    - outcome (d): `'Colby decides' in '(d) the runs differ: a third play decides: valid-07-turn180 TURNED0001'` was false.
  - `tests/test_probe_step_sides.py` with `-n 0`: 51 passed.
  - `scripts.affected_tests --run`: exit 0, 100 passed (the two files above). Run with `PYTEST_ADDOPTS="-n 0"` so it used one process.
  - `--judge turned`, before against after, over the saved runs (15 lines, 1 differs):
    ```
    14c14
    < (d) the runs differ: a third play decides: valid-07-turn180 XTTLUL934M
    ---
    > (d) the runs differ: the judge takes no majority; Colby decides from the frames: valid-07-turn180 XTTLUL934M
    ```
  - `--judge second`, before against after: 38 lines, no difference. The dry run (no flag), before against after: no difference.
  - `--upload` over a copy of the real `screenshots/step_turned/`, in the session's scratch folder, with the upload replaced by a function that stops the run. Before the fix all 4 files were written again with the same bytes. After the fix none was written, and the exit code was 0.
  - The same copy with the first row's stored upload changed to other bytes: exit code 2, no file written, the row and its file as stored, and stdout said `board: the manifest holds code XTTLUL934M for other bytes (sha256 d06b2303...): that code and valid-07-turn180.course are kept, and these bytes are not uploaded`.
  - Two deliberately broken versions of the fix, each run once and then restored. Without the save after each upload, 3 tests fail. With a stale stored row allowed to be replaced, 1 test fails.
  - `screenshots/step_turned/manifest.json`: sha256 `e9797138b2694852...` before and after. No file under `screenshots/` is newer than this report's open half.
  - `ruff check .`: `All checks passed!`. `mypy scripts/probe_step_turned.py`: 2 errors before and 2 after, the same two.
- **Decisions made inside the task:**
  - `publish` takes the stored rows in place of the sha256-to-code table, because the rule that keeps a stored code belongs where the upload is decided, and it needs each stored row's name, bytes and file.
  - A course whose stored upload is of other bytes is not uploaded again. This is the one change to what the probe uploads. The module allows one upload a course (`MAX_UPLOADS`), and the manifest holds one row and one file a course, so a second upload could only push the first out.
  - That course is reported through the row's `wrong` list, the list the judge already uses for "the manifest holds no code for these bytes". So the dry run names it too and exits 2. Before, the dry run printed `code None`, "nothing wrong" and exit code 0 for such a board (inferred from the old code, not run).
  - `--upload` that uploads nothing writes nothing, even when no manifest exists yet. Before, it wrote a manifest of rows with no code (inferred from the old code, not run).
  - What `save` is handed starts from the stored rows, so a stored row whose name is no longer in `TURNED` stays in the manifest after a later upload. Before, it was dropped. Both halves are inferred from the code. There is no test, because no such name exists.
  - The words for (d) follow s59-t66's friction line, which asked that such an outcome "say who decides and from what".
  - The new tests run the whole command, `main`, in a temporary folder with a fake upload. They tell "written again with the same bytes" from "not written" by setting each file's write time to 2001 first.
  - The failing tests are their own commit before the fix, so the history shows them fail and then pass.
  - The two `mypy` errors already in the file were left alone (see *For the record*).
- **For the record:**
  - `scripts/probe_step_sides.py --upload` has the same defect, and no open task covers it. Measured: over a copy of `screenshots/step_sides/` with the upload blocked, all 19 files were written again with the same bytes. Inferred from the same lines of code: a pick that builds other bytes would be uploaded again and its stored code and file replaced. The fix here carries over line for line.
  - `XTTLUL934M` (valid-07-turn180) still stands under (d). Its three saved runs read missed, missed, finished. The judge gives no verdict, and the line now says the call is Colby's. s59-t66's report counts it a finish by inference from pixel counts and by eye.
  - The plan file `scripts/night_plans/s59-step-turned.json` and s59-t66's report still say for (d) that "a third play decides". They are the record of what was declared, and a test pins them word for word. The judge's line now differs from them on purpose, and a comment above `HEADS` says why.
  - `mypy scripts/probe_step_turned.py` reports 2 errors that were there before this task: `Turned.original` returns what `parse_course` returns, which is untyped, and `judge_turned` joins a path with a code that may be `None`.
  - Not covered: an upload that succeeds while the run dies before `save` loses its code. That gap was there before and is unchanged.
- **Friction:**
  - The brief gave `python -m scripts.affected_tests --run` for the wider check and also said "one process at a time". That tool runs pytest with the project's default `-n auto`, one worker a core. The task set `PYTEST_ADDOPTS="-n 0"` for it.
  - The template says of *What changed* that "the commit is the one that adds this report". Here the work is in two earlier commits on the branch, so the line names them.
- **Next:** the lead appends `TASK-CLOSED s59-t73 DONE` and merges branch `s59-t73`. A new task for `scripts/probe_step_sides.py --upload`, if Colby or the lead wants the same fix there.
