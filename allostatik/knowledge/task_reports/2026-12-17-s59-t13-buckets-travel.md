# s59-t13 — both buckets travel with the code: goal hidden into night.json and deliver's printout, switch-one-marble into deliver.json

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** Make Colby's two buckets findable wherever a handed-out code is recorded: the *goal hidden* mark (calls 3 and 5) reaches `night.json`'s `handed_out` and deliver's printed hand-out lines, and the *switch, one marble* mark (call 8, `TrackVerdict.switch_one_marble`) reaches each `deliver.json` row and a top-level list, and `night_report` prints both.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`, `scripts/night.py`, `tests/test_night.py`, `scripts/night_report.py`, `tests/test_night_report.py`, `scripts/night_coverage.py`, `tests/test_night_coverage.py`
- **Budget:** 90 minutes, no renders, no uploads; tests at `-n 1` (the Mac is low on memory).
- **Done check:**
  1. *Step:* carry the marks; leave labels and the hand-out rule untouched.
  2. *True after:* the s59-t3 reviewer's `night_mark.py` and `stdout_mark.py` (in `/private/tmp/claude-501/s/526551741206/scratchpad/review-t3/`) print the mark; a deliver run whose candidate the checker marks switch-one-marble stores it; old `deliver.json` and `night.json` files still read.
  3. *Miss cases:* a label or the hand-out rule changed; the mark printed but not stored; an old file fails to read.
  4. *Reads:* the reviewer's two scripts, s59-t3's and s59-t5's reports.
  5. *Check:* the named tests pass at `-n 1`, and the report quotes both reviewer scripts' output after the fix.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
