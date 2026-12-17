# s59-t11 — the night's stop rules, after review: dead boots that are not swap, the plan's last round, the cap before the wait

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Fix what the adversarial review of s59-t1 found in `scripts/night.py`: low-swap dead boots that never stop the night, a plan that ends on three dead boots exiting 0, the swap wait running before the upload-cap check, and `GRADER_PLAYS` still 2 now that each boot plays three grader codes.
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* (1) a second swap wait with no played round since the first stops the night as dead boots (D132's stop, kept for dead boots the wait did not cure; Colby's rule still gets its one wait); (2) three dead boots at the plan's end stop as dead boots, exit 4, not "plan finished"; (3) the upload cap and window are checked before a wait starts; (4) `GRADER_PLAYS` = 3; the stop text for a wait whose swap was unreadable says unreadable; a resumed night closes a wait a crash left open.
  2. *True after:* the reviewer's scripts in `/private/tmp/claude-501/s/526551741206/scratchpad/review-t1/` (scenario E of `night_resume.py`, `plan_once_old_vs_new.py`, `night_wait.py`'s upload-cap-after-dead, `grader_plays.py`) give the expected outputs, and tests pin each.
  3. *Miss cases:* the second-wait guard fires after a wait that was followed by a played round; the wait skipped when swap is over 10 GB; Colby's resume path broken; exit codes renumbered.
  4. *Reads:* the reviewer's scripts and their outputs, s59-t1's report, `tests/test_night.py`.
  5. *Check:* `tests/test_night.py` and `tests/test_night_report.py` pass at `-n 2`, and the report quotes each reviewer script's output after the fix.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
