# s59-t23 — deliver refuses abbreviated flags, so a plan cannot slip `--no-controls` past the runner

**Status:** OPEN

**In one paragraph:** _written at close_

## Open (written before the work)

- **Goal:** The integration review found a plan round with `--no-c` reaches deliver as `--no-controls` (argparse accepts unique prefixes), skipping all three grader checks the night assumes run in every boot; `night.parse_round` compares exact strings. Turn off abbreviation in deliver's parser.
- **Scope:** `scripts/deliver.py`, `tests/test_deliver.py`
- **Budget:** 15 minutes; tests at `-n 1`.
- **Done check:**
  1. *Step:* `allow_abbrev=False` in `deliver.build_parser`; a test that `--no-c` and `--dry` are refused.
  2. *True after:* deliver exits with a usage error on an abbreviated flag; every full flag still parses.
  3. *Miss cases:* a full flag the plans use stops parsing.
  4. *Reads:* `/private/tmp/claude-501/s/526551741206/scratchpad/review-int/abbrev.py`; the flags in `scripts/night_plans/` and `scripts/night.py`.
  5. *Check:* the review's script shows the refusal, and `tests/test_deliver.py` and `tests/test_night.py` pass at `-n 1`.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
