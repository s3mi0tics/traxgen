# s59-t28 — night_report flags a code handed out by more than one round

**Status:** open

## Open (written before the work)

- **Goal:** Build the cheap always-on signal s59-t2 named: `night_report` prints a warning line for any code a night handed out in more than one round (s58's repeat was found only by reading deliver.json files by hand, s58-t67).
- **Scope:** `scripts/night_report.py`, `tests/test_night_report.py`
- **Budget:** 60 minutes; no renders, no uploads; tests with `-n 1` (a night is running on the emulator).
- **Done check:**
  1. *Step:* `night_report` collects handed-out codes per round and prints one line per code seen in two or more rounds, naming the rounds; tests.
  2. *True after:* s58's first night (`screenshots/night/20261207-231939`) reports its repeated codes; a night with no repeats prints no such line; the rest of the report is unchanged.
  3. *Miss cases:* a code listed twice inside one round counts as a repeat; probe rounds (no hand-outs) break it; the warning goes to a place the summary line does not show.
  4. *Reads:* `scripts/night_report.py`, `screenshots/night/*/night.json` and each round's `deliver.json`, s58-t67's report.
  5. *Check:* affected tests pass with `-n 1`; `uv run python -m scripts.night_report screenshots/night/20261207-231939` shows the repeat line, quoted in the report.
