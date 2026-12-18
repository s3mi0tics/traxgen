# s59-t26 — a course that never played is labelled not played (morning item 5, built on a branch for Colby's yes)

**Status:** open

## Open (written before the work)

- **Goal:** Build s59-t2's proposal on branch `s59-t26`: a new `RunLabel` value `not played` for a course that never loaded or got no frame after play, in place of `rejected`; not in `HANDED_OUT`, so the hand-out rule does not change. It merges only on Colby's yes to morning item 5.
- **Scope:** `traxgen/trail.py`, `tests/test_trail.py`, `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 90 minutes; no renders, no uploads; tests with `-n 1` (a night is running on the emulator).
- **Done check:**
  1. *Step:* add `RunLabel.NOT_PLAYED`; `deliver.judge` gives it to a never-played candidate; tests for both; affected tests pass.
  2. *True after:* a never-played candidate reads `not played`; a seen miss still reads `rejected`; the planted-miss grader and `night.grader_alarm` still key on the verdict `no run` and do not change; nothing labelled `not played` is handed out.
  3. *Miss cases:* the new label leaks into `HANDED_OUT`; a played-but-UNJUDGED run (`trail.label_run`'s 'run not judged') changes label; a stored record with `rejected`/`never played` stops reading.
  4. *Reads:* `trail.RunLabel`, `deliver.judge`, `deliver.HANDED_OUT`, `deliver.grade_planted_miss`, `night.grader_alarm`; s59-t2's report, *For the record*.
  5. *Check:* the affected tests (`scripts.affected_tests --base <open commit>`) pass with `-n 1`; a test pins that `not played` is not in `HANDED_OUT`.
