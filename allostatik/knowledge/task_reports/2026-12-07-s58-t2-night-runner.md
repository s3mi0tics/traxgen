# s58-t2 — night runner: deliver rounds under D132's stop rules

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** One command runs `deliver` rounds back to back through the night and applies D132's stop rules by itself.
- **Scope:** `scripts/night.py`, `tests/test_night.py`; `scripts/deliver.py` and `tests/test_deliver.py` only for additive output the runner needs (never the hand-out rule).
- **Budget:** 90 minutes, no renders, no uploads.
- **Done check:**
  1. *Step:* write `scripts/night.py`: rounds run `deliver` as a subprocess with settings from a schedule (cover, plain, rails, levels, with-climb, random sub-palettes); before each round it checks swap; it counts uploads across rounds; it writes `screenshots/night/<stamp>/night.json` after every round.
  2. *True after:* each D132 stop rule ends the night with its reason in `night.json`: the time window, 750 uploads, three dead boots in a row, swap over 5 GB before a boot, a grader alarm (deliver exit 5), a round missing its declared outcome twice running.
  3. *Miss cases:* a rule that is documented but untested; `night.json` written only at the end, so a crash loses the night; the upload count guessed rather than read from deliver's own manifest; a dead boot read as a grader alarm or the reverse.
  4. *Reads:* `tests/test_night.py`, run against a fake deliver; `scripts/deliver.py`'s exit codes and manifest fields.
  5. *Check:* each stop rule has a test that fails when that rule's code is deleted (shown by deleting it once), and `--dry-run` prints the round schedule.
- **Outcomes declared before any live run:** none, because there is no live run in this task.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
