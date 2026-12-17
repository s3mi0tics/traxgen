# s59-t1 — the night's stop rules: the planted level miss in every boot, and Colby's dead-boot swap wait

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Merge `s58-t20` (the planted level miss `9SJW2ZA42P` in every boot) with `night.py`'s `grader_alarm` reading `planted_level_miss`, and replace the swap stop with Colby's s59 rule (`knowledge/docs/s59-colby-calls.md`, calls 1 and 2).
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 120 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* merge `s58-t20`; make `grader_alarm` read `planted_level_miss`; remove `--swap-limit-gb` and the swap-before-boot stop; after three dead boots in a row, read swap every 5 minutes for up to 1 hour, logging swap and free memory each time in `night.json`; stop the night if swap is still over 10 GB at the hour; if it drops under 10 GB, resume and reset the dead-boot count; make sure a dead boot is never a grader alarm (a round with no judged plays does not count toward "missed its declared outcome twice running").
  2. *True after:* `s58-t20`'s commit is in the branch; a boot that hands out or never plays the planted level miss raises a grader alarm; the wait runs with an injected clock and swap reader; an old `night.json` holding `swap_limit_mb` still resumes; `night --dry-run` prints the new rule.
  3. *Miss cases:* `grader_alarm` ignores `planted_level_miss`; the wait really sleeps in tests; a dead-boot round counts as a missed declared outcome, so two dead boots raise a grader alarm before Colby's rule can fire; resuming an s58 `night.json` fails; the hour is counted from the wrong boot.
  4. *Reads:* `tests/test_night.py`, `tests/test_deliver.py`, the `night --dry-run` output, `s58-t20`'s report.
  5. *Check:* the pinned tests pass under `uv run pytest -n 2`, `scripts.affected_tests` passes, and the report quotes the dry run's rule line.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
