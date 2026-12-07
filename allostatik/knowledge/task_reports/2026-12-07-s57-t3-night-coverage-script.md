# s57-t3 — the coverage script for a limits night (D132)

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** A script that reads `deliver.json` files and prints, per piece in a palette, which placements (rotation, with or without rails, height) have appeared in a handed-out course, and whether a limits night's coverage finish line is met.
- **Scope:** scripts/night_coverage.py,tests/test_night_coverage.py
- **Budget:** 2 hours, no renders.
- **Done check:**
  1. *Step:* as the goal.
  2. *True after:* `uv run python -m scripts.night_coverage [--since STAMP] [--palette vertical-starter]` prints a coverage table and a one-line verdict `coverage: MET` or `coverage: N of M placements missing`, exit 0 met / 1 not met; tests on synthetic deliver.json files cover met, missing and empty cases.
  3. *Miss cases:* counts a course that was played but not handed out; counts placements the search cannot produce as missing forever, so the line can never be met; reads only one deliver.json layout when older runs wrote another.
  4. *Reads:* `screenshots/deliver/*/deliver.json` and `played.json`, `traxgen/route_search.py` for what the search can place, `knowledge/docs/unattended-loop-proposal.md` decision 4.
  5. *Check:* the test suite file passing, and the script's output over the real `screenshots/deliver/` quoted in the report.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

_written at close_
