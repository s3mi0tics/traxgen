# s58-t25 — night_report.py

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** One command that turns a night's records into the morning summary: rounds, codes by label, coverage, uploads, boots, stop reason, and tokens.
- **Scope:** `scripts/night_report.py`, `tests/test_night_report.py`.
- **Budget:** 60 minutes, no renders.
- **Done check:**
  1. *Step:* read `screenshots/night/<stamp>/night.json` and its rounds' `deliver.json`, plus any deliver folders named on the command line, run `night_coverage`'s count and `night_tokens` for the window, and print a short plain-text summary.
  2. *True after:* `uv run python -m scripts.night_report <night folder> [--also <deliver folder>...]` prints the summary for tonight.
  3. *Miss cases:* codes counted twice across rounds; a round with no deliver.json crashing it; tokens for the wrong window.
  4. *Reads:* tonight's night and deliver folders, `scripts/night_tokens.py`, `scripts/night_coverage.py`.
  5. *Check:* the test pins the summary on fixture folders, and the real run on tonight's folders prints 20 codes, 20 verified.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
