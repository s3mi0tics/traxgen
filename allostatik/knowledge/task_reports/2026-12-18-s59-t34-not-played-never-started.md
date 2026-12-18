# s59-t34 — not played also covers a run whose play never started

**Status:** open

## Open (written before the work)

- **Goal:** Close the gap the fresh reviewer found in s59-t26 (Colby's yes to morning item 5): a course that loaded but whose play never started (the stop square shows in no frame; `judge_finish` says UNJUDGED, 'the stop square never showed') is labelled `not played`, not `rejected`. A run that had not ended stays `rejected`; a pale play button stays `rejected` and wins over not played.
- **Scope:** `traxgen/android.py`, `tests/test_finish_burst.py`, `traxgen/trail.py`, `tests/test_trail.py`, `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 60 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* give `FinishReading` a structured way to say play never started (not a reason-string match); `label_run` returns NOT_PLAYED for it after the placement check; tests.
  2. *True after:* the four s58 rows the reviewer named (7PKWT6J77A, D8V4NGJDVP, ZZ38DBX7XD, CC4H4G2QKH in `screenshots/deliver/20261201-035316`) read `not played`; a run that had not ended reads `rejected`; the day night's step-down boards (pale button, no stop square: UZZS7P4JUP, G8N55XYU7J) read `rejected`; nothing labelled `not played` is handed out; old stored readings still load.
  3. *Miss cases:* a reason-string match; the pale-button case labelled not played; `grader_alarm`/`grade_planted_miss` changed (they key on the verdict `no run`); a stored FinishReading without the new field failing to load.
  4. *Reads:* `traxgen/android.py` `judge_finish`/`FinishReading`; `traxgen/trail.py` `label_run`; `scripts/deliver.py` `judge`; the reviewer's finding (below in this report once closed).
  5. *Check:* affected tests pass with `-n 1`; a scratch run of `deliver.judge` over the four rows quoted.
