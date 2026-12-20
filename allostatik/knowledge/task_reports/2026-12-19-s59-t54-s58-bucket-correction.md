# s59-t54 — a committed correction puts five s58 hand-outs in the goal-hidden bucket (Colby's call 15)

**Status:** open

## Open (written before the work)

- **Goal:** Add a committed correction that marks `MZUAK96LU6`, `VJ4CM76ARU`, `GMLEHTJNTT`, `TV7WBR7QUI` and `XM353ZDJNJ` goal-hidden (unverified valid, in the bucket) instead of verified, and make `scripts.night_report` read it, so a report on the s58 nights shows them corrected and says so; the night records on disk stay untouched.
- **Scope:** `scripts/label_corrections.py`, `tests/test_label_corrections.py`, `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 60 minutes; no renders, no adb.
- **Done check:**
  1. *Step:* one module holds the corrections (code, stored label, corrected label, the goal-hidden mark, why, who decided, which task re-judged it); `night_report` applies them where it reads a hand-out's label and marks each corrected line; tests on a fake night with one corrected and one plain code.
  2. *True after:* a night_report over an s58 night shows those five as goal-hidden with a correction mark, and every other code as stored; no file under `screenshots/` changes.
  3. *Miss cases:* a correction that edits deliver.json or night.json; a code matched loosely (prefix, case) so a wrong code is corrected; a correction silently applied with no mark in the report.
  4. *Reads:* s59-t3's report and the s59 morning report (who re-judged the five, from which frames); `scripts/night_report.py`; the s58 nights under `screenshots/night/`.
  5. *Check:* affected tests pass with `-n 1`; `night_report` on one real s58 night quoted for one corrected code.
