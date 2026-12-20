# s59-t54 — a committed correction puts five s58 hand-outs in the goal-hidden bucket (Colby's call 15)

**Status:** DONE (one finding for Colby: two of the five codes were never handed out; see *For the record*)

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

## Close

- **What happened:**
  - I re-judged all five codes from their saved frames with today's code before writing anything. A scratch script (`rejudge_five.py` in the session scratchpad) rebuilt each course from its `cN.course` (sha256 checked against the row), read the run's `frames.json`, and called `deliver.judge`, the same path a deliver run takes. All five read `unverified valid` with `goal_hidden` true. The reason was the same each time: "goal (-3, 5) is drawn under the raised part of the route, so the last frame cannot tell". All five are stored `verified`.
  - Who re-judged them first: s59-t47 found all five ("Seen on the way"), and s59-t3 had read three of them (`MZUAK96LU6`, `TV7WBR7QUI`, `XM353ZDJNJ`). s58-t23 had checked `MZUAK96LU6`, `TV7WBR7QUI` and `XM353ZDJNJ` by eye. The eye saw each marble reach its hidden goal.
  - Where they are: `MZUAK96LU6`, `VJ4CM76ARU` and `GMLEHTJNTT` are in `screenshots/deliver/20261207-224309/`. That was a deliver run started at 22:43, before the night runner started, so it belongs to no `night.json`. `TV7WBR7QUI` and `XM353ZDJNJ` are in round 1 of night `20261207-231939`.
  - I built `scripts/label_corrections.py`. It holds one frozen `Correction` per code and `reported_label(code, stored)`. That function returns the label to report and the correction it applied, or the stored label and `None`.
  - `night_report` now reads every stored label through `reported_label`. That covers three places: a deliver folder's codes, `night.json`'s fallback once a folder is gone, and each round line's verified count. A corrected code gets the goal-hidden mark and a note. The codes count says how many were corrected.
- **What changed:**
  - `scripts/label_corrections.py` (new): `Correction`, `CORRECTIONS` (the five codes), `reported_label`.
  - `scripts/night_report.py`: new `add_code` (label, marks and correction for one code) and `code_line`; `round_line` reports `N corrected`; the codes count adds `; N corrected`; one docstring sentence.
  - `tests/test_label_corrections.py` (new): 15 cases, covering the five codes, an exact match, a stored label the correction does not expect, and an unknown or loosely matching code (case, prefix, longer, whitespace).
  - `tests/test_night_report.py`: one test, run twice: a fake night with one corrected code and one plain code, read from `deliver.json` and again from `night.json` alone.
- **Evidence:**
  - `pytest -q -n 1 tests/test_label_corrections.py tests/test_night_report.py`: `36 passed in 0.49s`. `affected_tests --base feaf869` names exactly those two files.
  - `ruff check` on the four files: `All checks passed!`
  - `night_report screenshots/night/20261207-231939 --also screenshots/deliver/20261207-224309 --no-coverage`, on the real records:
    - `  round 1 cover: played, 12 handed out (10 verified, 2 corrected), declared 6: met; 12 uploads, 15 min`
    - `codes: 20 (17 verified, 3 unverified valid, 3 of them goal hidden; 3 corrected)`
    - `TV7WBR7QUI  unverified valid, goal hidden (corrected from verified: Colby's call 15, 2026-12-19)`
    - The same note appears on `XM353ZDJNJ` and `MZUAK96LU6`. The other 17 codes read `verified`, as stored.
  - `task_check`: `s59-t54: in scope -- 5 files changed since open commit feaf869, all declared`.
  - The night records were not changed. Their modification times are still 2026-12-07 (`night.json` 23:35:06, the two `deliver.json` files 23:02:03 and 23:35:06).
- **Decisions made inside the task:**
  - `reported_label` returns the `Correction` itself, not a bool. The report needs the correction's mark and who decided it, and `None` already says "not corrected".
  - The correction applies only when the stored label is `verified`, the label it was written against. Any other stored label is reported as it is.
  - A code matches only exactly, through a dict lookup. No case folding, no prefix match.
  - The round line's verified count reads corrected labels as well. Otherwise it would say 12 verified while the codes count says 10.
  - `rejudged_by` reads "s59-t47 (re-run in s59-t54)": s59-t47 is the task that re-read all five, and this task measured them again.
  - `Correction` has no check that `goal_hidden` implies an unverified-valid label. The five entries are written once, in one place.
- **For the record:**
  - **Two of the five were never handed out.** `VJ4CM76ARU` (row c13) and `GMLEHTJNTT` (row c14) are rows of `20261207-224309` with `delivered: true`. That run's `--count` was 8, and its top-level `delivered` list holds 8 codes without them. Under `night_coverage`'s rule, they were played and not handed out. s58-t23's audit also counts 8 hand-outs from that run. So `night_report` never lists them, and their two corrections are inert there. s59-t47 and `s59-seen-finish-vs-rules.md` call all five "hand-outs". That reading went by the rows' `delivered` flag and overstates by two. The handed-out three are `MZUAK96LU6`, `TV7WBR7QUI` and `XM353ZDJNJ`. I kept all five, as call 15 named them. Removing the two is one line, if Colby prefers.
  - `MZUAK96LU6` shows up only with `--also screenshots/deliver/20261207-224309`, because its run is in no `night.json`.
  - `night_coverage` still reads stored labels and does not apply corrections. It was not in this task's scope. Its table marks a placement held only by unverified courses with `~`. If it read corrections, a placement that only these three hold would move from `+` to `~` (inferred, not run).
- **Next:** decide whether `night_coverage` should read `label_corrections` too, and whether the two codes that were never handed out stay in the list.
