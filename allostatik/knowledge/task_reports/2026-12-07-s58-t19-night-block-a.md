# s58-t19 — night runner, block A (to 02:30)

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)

- **Goal:** Run the night runner unattended until 02:30, rotating cover, levels, rails, with-climb, a random palette and plain rounds, under D132's stop rules.
- **Scope:** nothing beyond the ledger and this report; the plan is `screenshots/night/s58-blockA.json` and the night writes `screenshots/night/<stamp>/night.json` (both gitignored). Runs from its own worktree at the open commit.
- **Budget:** until 02:30; at most 124 uploads by the runner's estimate.
- **Done check:**
  1. *Step:* `caffeinate -di uv run python -m scripts.night --plan screenshots/night/s58-blockA.json --repeat --until 02:30`.
  2. *True after:* `night.json` lists every round with its exit code, handed-out codes and their labels, uploads, and the stop reason; the night ended on a D132 stop rule or the window.
  3. *Miss cases:* a round's codes counted without labels; a grader alarm that did not stop the night; the window overrun; a stop with no reason written.
  4. *Reads:* `night.json`, each round's `deliver.json`, `night_coverage`.
  5. *Check:* `night.json` names a stop reason; summed over rounds it reports codes handed out by label, uploads, and boots; and every handed-out code's round says `grader: ok`.
- **Outcomes declared before any live run:** each round's `min_handed_out` in the plan (cover 6 of 12, levels 4 of 10, rails 5 of 10, with-climb 2 of 5, palette 1 of 4, plain 6 of 10); no grader alarm; the night ends on the 02:30 window; coverage reaches 0 of 95 missing within the first cover round.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
