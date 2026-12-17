# s59-t23 — deliver refuses abbreviated flags, so a plan cannot slip `--no-controls` past the runner

**Status:** DONE

**In one paragraph:** A night plan could switch off the grader by abbreviating a flag: `--no-c` reached deliver as `--no-controls`. deliver's parser now refuses abbreviations, and because the night checks every plan round through that parser, such a plan is refused before the night starts.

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

- **What happened:** One argument, `allow_abbrev=False`, in `deliver.build_parser`, and two tests. The review's script now prints `deliver refuses` for `--no-c`, `--dry`, `--ou` and `--see`, and `belong to the runner` for `--no-controls`. The hole predates s59 (present at c363da4).
- **What changed:** `scripts/deliver.py` (one line), `tests/test_deliver.py` (two tests).
- **Evidence:** `s59-t23: in scope`; `tests/test_deliver.py` and `tests/test_night.py`: 166 passed; ruff clean.
- **Decisions made inside the task:** Fixed in deliver's parser rather than in `night.RUNNER_FLAGS`, so every caller of deliver gets it.
- **For the record:** D132's grader checks now cannot be skipped by an abbreviated flag in a plan.
- **Friction:** None.
- **Next:** None.
