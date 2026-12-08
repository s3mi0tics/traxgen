# s58-t52 — piece timing refitted with tonight's runs

**Status:** OPEN

**In one paragraph:** (written at close)

## Open (written before the work)
- **Goal:** Tonight added dozens of played runs with frame times (deliver rounds, boards, races). Refit `piece_timing`'s trail fit with them and report whether the held-out error moves, so race mode's predictions rest on the most data.
- **Scope:** this report only.
- **Budget:** 45 minutes, no renders.
- **Done check:**
  1. *Step:* run `piece_timing` (trail fit) as s58-t26 left it, on the runs before tonight (`--before` or by folder date) and on all runs now; compare runs used, per-kind times and held-out error.
  2. *True after:* a before/after table, and the race-search boards' predicted times recomputed under the new fit.
  3. *Miss cases:* tonight's runs not picked up because of where they are stored; runs counted twice; a better error claimed from the training runs.
  4. *Reads:* `scripts/piece_timing.py`, tonight's deliver and finish-frames folders, `screenshots/race_search/race_search.json`.
  5. *Check:* each number names the command that printed it.
- **Outcomes declared before any live run:** none, because there is no live run.

## Close

- **What happened:**
- **What changed:**
- **Evidence:**
- **Decisions made inside the task:**
- **For the record:**
- **Friction:**
- **Next:**
