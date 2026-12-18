# s59-t40 — the second reviewer's three low findings on the cause record

**Status:** open

## Open (written before the work)

- **Goal:** Fix three low findings from s59-t37's second review, each inside Colby's approved rule (morning answers 4): (1) a candidate whose play never started (`not played`) does not count as 'a candidate played' when deciding a round is check-not-loaded (`scripts/night.py` ~658); (2) `deliver.grade_planted_miss` checks the label and `delivered` before returning 'not judged' for an unjudged verdict, so a planted check that would be handed out is always an alarm, and its wrong comment (~331-335) about the level miss's trail ends is corrected; (3) a deliver exit 5 (grader alarm) whose deliver.json can't be read is an alarm, not an error round ('unsure is a stop').
- **Scope:** `scripts/night.py`, `tests/test_night.py`, `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 60 minutes; no renders, no adb; tests with `-n 1`.
- **Done check:**
  1. *Step:* one test per finding, each failing on main first; the fixes; the reviewer's scratch cases re-run.
  2. *True after:* `[D, boot with only not-played candidates and a tutorial level miss, D, same]` with swap high takes the swap wait (no exit 7 before it); an unjudged + unverified-valid + delivered planted miss is a grader alarm; exit 5 with a corrupt deliver.json stops the night as an alarm; the five sequences from s59-t37 still give 4, 7, 7, 0, 7.
  3. *Miss cases:* a played round reclassified; `grader_alarm` changing for a check that ran and judged right; a fix wider than the three findings.
  4. *Reads:* the second reviewer's findings (verbatim in this report's Close); scratch scripts `review-t37-*`; `scripts/night.py`, `scripts/deliver.py`.
  5. *Check:* affected tests pass with `-n 1`.
