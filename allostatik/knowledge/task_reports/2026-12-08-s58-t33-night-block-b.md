# s58-t33 — night runner, block B (to 04:00, swap limit 10 GB)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Run the night runner unattended until 04:00 under D132's stop rules, with the swap limit at 10 GB by Colby's one-night exception (s58), rotating cover, levels, rails, with-climb, a random palette and plain rounds.
- **Scope:** nothing beyond the ledger and this report; plan `screenshots/night/s58-blockA.json`, night record under `screenshots/night/` (gitignored). Runs from its own worktree at the open commit, which carries s58-t27's limit option and s58-t31's per-boot memory readings.
- **Budget:** until 04:00; the runner's estimate caps uploads.
- **Done check:**
  1. *Step:* `caffeinate -di uv run python -m scripts.night --plan screenshots/night/s58-blockA.json --repeat --until 04:00 --swap-limit-gb 10`.
  2. *True after:* `night.json` lists every round with exit code, handed-out codes and labels, uploads, and swap and memory free before its boot, and a stop reason.
  3. *Miss cases:* a round with no memory reading; a grader alarm that did not stop the night; a stop with no reason; the window overrun.
  4. *Reads:* `night.json`, each round's `deliver.json`, `night_report`.
  5. *Check:* `night_report` on the night folder prints every round, codes by label, and the stop reason, and every round in `night.json` has a `swap_mb`.
- **Outcomes declared before any live run:** each round's `min_handed_out` in the plan (cover 6, levels 4, rails 5, with-climb 2, palette 1, plain 6); no grader alarm; the night ends on the 04:00 window, or on a stop rule named with its reading.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
