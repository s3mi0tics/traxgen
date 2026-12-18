# s59-t37 — the cause record's review fixes, and a planted check that was never judged no longer passes

**Status:** open

## Open (written before the work)

- **Goal:** Merge branch `s59-t33` into this task's branch and fix the fresh reviewer's findings so it matches Colby's approved rule (morning answers 4: a check that won't load 'doesn't count toward your swap rule'; two in a row stop the night): (1) a check-not-loaded round neither counts toward nor resets the dead-boot run, and the two-in-a-row stop counts check-not-loaded rounds across dead boots between them, reset only by a round that played; (2) a settle-wait timeout whose frames were unreadable or near-white is not 'course never settled' (one-course) but the matching whole-boot or loading cause; (3) a corrupt grader frames.json cannot crash the runner; (4) the grader hole s59-t34 named: a planted check whose verdict is `unjudged` (never started, or had not ended) passes `deliver.grade_planted_miss` today, though its docstring says it must have played; it becomes a check that was not judged, never a pass.
- **Scope:** `scripts/boot_cause.py`, `tests/test_boot_cause.py`, `scripts/emulator.py`, `tests/test_emulator.py`, `tests/test_emulator_session.py`, `scripts/render_course.py`, `tests/test_render_course_script.py`, `scripts/probe_finish_frames.py`, `tests/test_probe_finish_frames.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`, `README.md`
- **Budget:** 120 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* merge `s59-t33`; fix (1)-(4) with a test each, each test failing on s59-t33's code; re-run the reviewer's attack sequences (scratch `review-t33-stoprules/test_attack.py`) and quote the new exits.
  2. *True after:* `[D,D,C]x4` with swap high stops as before s59-t33 (exit 4 after the swap wait); `[D,C]x6` stops; after one swap wait, `D x3, (C,D)x4, D` stops on the no-second-wait guard; `C,P,C` does not stop; `C,D,C` stops on two checks not loaded; a planted miss with verdict `unjudged` is never a pass and never a grader alarm; the classifier still reproduces s59-t31's table except the one explained C1-to-C3 file.
  3. *Miss cases:* a check-not-loaded round that resets the dead-boot run; an unjudged planted miss read as a grader alarm (it did not run wrong, it did not run); a whole-boot cause read as one-course; `grader_alarm` changing for a check that ran and judged wrong.
  4. *Reads:* the reviewer's report (in this report's Close); s59-t33's report; `scripts/night.py` `BOOTED`, `dead_boots_in_a_row`, `dead_boots_stop`, `checks_not_loaded`; `scripts/boot_cause.py`; `scripts/deliver.py` `grade_planted_miss`; s59-t34's report (the grader hole).
  5. *Check:* affected tests pass with `-n 1`; the attack sequences' exits quoted; a fresh reviewer runs on the night.py and deliver.py diff before merge.
