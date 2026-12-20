# s59-t60 — a sample of the search courses the step-down rule changed, played: does the rule hold on generated courses? (boards and a plan, no checker change)

**Status:** open

## Open (written before the work)

- **Goal:** The step-down rule (s59-t45, merged 2026-12-19) was measured on 22 hand-built boards and changes 70,904 search courses: 56,036 to VALID, 14,868 to INVALID. The night's first four rounds played 32 candidates and none was one of them (measured). Build a probe that samples those courses evenly from the search, uploads about 24 newly VALID and 8 newly INVALID ones, and judges each played course: a newly VALID one is seen to finish, a newly INVALID one is refused with a pale play button. The checker does not change.
- **Scope:** `scripts/probe_step_sample.py`, `tests/test_probe_step_sample.py`, `scripts/night_plans/s59-step-sample.json`
- **Budget:** 90 minutes; no emulator, no adb; uploads only with `--upload`, 36 at most; single-process niced CPU (a night is running).
- **Done check:**
  1. *Step:* the sample is drawn by stride from the search (the same enumeration as the night's deliver rounds at their widest), keeping a course when main's checker and the checker before the rule (0cff52d) disagree; it covers the lower pieces and pad heights the search holds, with counts; `--upload` and `--judge` in the night's probe-round form; a plan with outcomes declared before any play.
  2. *True after:* each uploaded course has its sha256, its lower piece, pad height and side, and its declared reading; the judge reads the play button and the trail with the grader's own functions and says agree, disagree or cannot tell per course.
  3. *Miss cases:* a sample that is the first N found, all one shape; a newly VALID course whose goal is hidden counted as a failure of the rule; the old checker loaded from the wrong commit; a judge that trusts the burst alone.
  4. *Reads:* `traxgen/route_search.py`, `scripts/plan_unknowns.py` (the step boards, `--upload`, `--judge`), the comparison script in the scratchpad (`t51/compare_checkers.py`) for loading an older checker beside main's, `traxgen/trail.py` `read_run` and `label_run`.
  5. *Check:* affected tests pass with `-n 0`; `scripts.night --plan scripts/night_plans/s59-step-sample.json --dry-run` accepts the plan.
- **Outcomes declared before any live run:** declared in the plan before any play. Newly VALID: the play button is white and each trail is seen to end in a goal (verified), or the goal is hidden under a level (no reading: says nothing about the rule). Newly INVALID: the play button is pale and no marble moves. A newly VALID course with a pale button, or seen to miss, says the rule's closed-side half is wrong for that piece and height: the code and shape go to Colby. A newly INVALID course that plays and finishes says the open-side half is wrong there.
