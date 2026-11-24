# s53-t3 — a control render that comes out wrong is a failed run (plan item 18)

**Status:** DONE

**In one paragraph:** A control render that comes out wrong is now a failed run. `traxgen.android.CONTROLS` records `KN6F459ZR3`'s screenshot md5, `6a0e12a3...`, the same in s36, s37, s39 and s53-t2. `check_control` lists what is wrong: a missing screenshot, a different hash, or `inactive` on a course known to be placed legally. `render_course` prints each one as `CONTROL FAILED: ...` and exits 4. Item 18 (a) and (b) are done. A non-control code is unaffected.

## Open (written before the work)

- **Goal:** when `render_course` renders a known control code, it checks the result against what the control is known to produce, and exits non-zero when it is wrong: (a) the screenshot's md5 against the recorded hash, (b) a play-button reading of `inactive`.
- **Scope:** `traxgen/android.py` (the known controls and the check), `scripts/render_course.py` (exit code and message), `tests/test_render_course_script.py`.
- **Budget:** 30 minutes, no renders (s53-t2's image is the live input).
- **Done check:**
  1. *Step:* a `CONTROLS` table in `traxgen/android.py` (`KN6F459ZR3` -> md5 `6a0e12a3...`), a `check_control` that lists what is wrong, and `render_course.py` exiting 4 when that list is not empty.
  2. *True after:* a control render with the wrong hash exits 4; a control render reading `inactive` exits 4; the good control exits 0; a non-control code is unaffected.
  3. *Miss cases:* the check runs only when `--detect-validity` is on, so a plain control render with a refused-looking image passes; a wrong hash prints but exits 0; a non-control code is failed for having no hash.
  4. *Reads:* the tests, with faked renders and real PNG bytes written to a temp dir; and s53-t2's real `screenshots/rendered_KN6F459ZR3.png`, checked once by `check_control`.
  5. *Check:* the tests pass, one per miss case, and `check_control` on s53-t2's image returns no problems.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:** I added the table and the check to `traxgen/android.py` (it now imports `hashlib`), and exit code 4 to `scripts/render_course.py`. There are 5 new tests: good control, wrong hash without `--detect-validity`, `inactive`, a non-control code, and no screenshot. I dropped a sixth test I'd drafted because it was circular: it skipped whenever the hash differed. In its place, I ran `check_control` once on s53-t2's real image, and it returned `[]`.
- **What changed:** `traxgen/android.py`, `scripts/render_course.py`, `tests/test_render_course_script.py`.
- **Evidence:** `s53-t3: in scope -- 3 files changed since open commit 6201288, all declared`. `tests/test_render_course_script.py`: 14 passed. `check_control` on `screenshots/rendered_KN6F459ZR3.png`: `[]`. The full suite has **1 failure outside this scope**, `tests/test_render_finish.py::test_the_cli_passes_both_flags_and_prints_the_finish`. It renders the control code with a fake screenshot path, and the check now correctly fails it. s53-t4 changes that test to a non-control code. Ruff is clean on the script and tests. `android.py` has one finding, N818, from before this task.
- **Decisions made inside the task:**
  - The hash is checked whether or not `--detect-validity` is on, because it is the cheaper and stronger check.
  - Exit code 4 is new, separate from 3, because "the run worked but measured the wrong thing" sends a human to a different place than "the automation failed".
  - The table lives in the library, not the script, so the unattended loop (item 20) can check a control at the start of each batch.
- **For the record:**
  - `plan.md` item 18: (a) and (b) are done (s53-t3). What's left is the "Load track" and "Track not found" dialogs, and the main-menu timeout saving no frame.
- **Friction:** a test outside the declared scope depended on the old behaviour. The routine's answer is a new task, and that's what was done.
- **Next:** s53-t4.
