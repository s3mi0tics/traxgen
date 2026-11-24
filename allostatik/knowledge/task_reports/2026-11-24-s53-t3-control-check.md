# s53-t3 — a control render that comes out wrong is a failed run (plan item 18)

**Status:** OPEN

**In one paragraph:** _written at close_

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
